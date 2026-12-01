import re
import uuid

from .agents import LocalAgent, create_specialist_agents
from .config import init_models
from .data import LOGISTICS, MEMBERS, ORDERS, POLICIES, PRODUCTS
from .middleware import reset_model_calls
from .prompts import ANSWER_SYSTEM, CLASSIFIER_EXAMPLES, CLASSIFIER_SYSTEM
from .schemas import ClassificationResult, RouterState, Task, UserContext


def _extract_first(pattern: str, text: str) -> str | None:
    match = re.search(pattern, text, flags=re.IGNORECASE)
    return match.group(0).upper() if match else None


def classify_local(query: str) -> ClassificationResult:
    parts = re.split(r"(?:，|,|；|;|\n|然后|再|并且|以及)", query)
    tasks: list[Task] = []
    for part in parts:
        text = part.strip()
        if not text:
            continue
        order_id = _extract_first(r"O\d{4}", text)
        product_id = _extract_first(r"P\d{3}", text)
        product_name = next((item["name"] for item in PRODUCTS.values() if item["name"] in text), None)
        if "物流" in text or "快递" in text:
            intent = "logistics"
        elif "库存" in text or "有货" in text:
            intent = "inventory"
        elif "订单" in text or order_id:
            intent = "order"
        elif "会员" in text or "权益" in text:
            intent = "membership"
        elif any(word in text for word in ("退货", "配送", "发货", "政策")):
            intent = "policy"
        elif product_name or product_id or any(word in text for word in ("价格", "多少钱", "商品")):
            intent = "product"
        else:
            intent = "other"
        policy_type = None
        if "退货" in text:
            policy_type = "return"
        elif "配送" in text or "发货" in text:
            policy_type = "shipping"
        tasks.append(Task(
            intent=intent,
            query=text,
            order_id=order_id,
            product_id=product_id,
            product_name=product_name,
            policy_type=policy_type,
        ))
    return ClassificationResult(tasks=tasks or [Task(intent="other", query=query)])


def classify_query(query: str, router_model=None) -> ClassificationResult:
    if router_model is None:
        return classify_local(query)
    structured = router_model.with_structured_output(ClassificationResult)
    prompt = [("system", CLASSIFIER_SYSTEM)]
    for user, example in CLASSIFIER_EXAMPLES:
        prompt.extend([("human", user), ("ai", str(example))])
    prompt.append(("human", query))
    return structured.invoke(prompt)


def _resolve_product(task: dict) -> str | None:
    if task.get("product_id") in PRODUCTS:
        return task["product_id"]
    name = task.get("product_name")
    return next((pid for pid, product in PRODUCTS.items() if name and name in product["name"]), None)


def execute_local_task(task: dict, context: dict) -> dict:
    intent = task["intent"]
    if intent == "product":
        product_id = _resolve_product(task)
        return {"intent": intent, "data": PRODUCTS.get(product_id, {"error": "未找到商品"})}
    if intent == "inventory":
        product_id = _resolve_product(task)
        if not product_id:
            return {"intent": intent, "data": {"error": "未找到商品"}}
        product = PRODUCTS[product_id]
        return {"intent": intent, "data": {"product_id": product_id, "name": product["name"], "stock": product["stock"]}}
    if intent in {"order", "logistics"}:
        order_id = task.get("order_id")
        order = ORDERS.get(order_id)
        if not order:
            return {"intent": intent, "data": {"error": "订单不存在"}}
        if order["user_id"] != context.get("user_id") and context.get("role") != "admin":
            return {"intent": intent, "data": {"error": "无权查看该订单"}}
        if intent == "logistics":
            return {"intent": intent, "data": LOGISTICS.get(order_id, {"error": "暂无物流记录"})}
        return {"intent": intent, "data": {"order_id": order_id, **order}}
    if intent == "membership":
        level = context.get("membership", "normal")
        return {"intent": intent, "data": {"membership": level, "benefits": MEMBERS.get(level, MEMBERS["normal"])}}
    if intent == "policy":
        policy_type = task.get("policy_type")
        return {"intent": intent, "data": {"policy_type": policy_type, "content": POLICIES.get(policy_type, "暂无对应政策")}}
    return {"intent": "other", "data": {"answer": "暂时无法归类，请补充商品、订单或政策问题。"}}


def _format_answer(query: str, results: list[dict]) -> str:
    lines = [f"关于“{query}”的查询结果："]
    for index, result in enumerate(results, 1):
        lines.append(f"{index}. {result['intent']}：{result['data']}")
    return "\n".join(lines)


def _is_model_service_error(error: Exception) -> bool:
    name = type(error).__name__.lower()
    message = str(error).lower()
    return any(term in name or term in message for term in ("openai", "ratelimit", "authentication", "credits", "api key"))


def _build_langgraph(router_model, answer_model, specialist_agents, checkpointer=None):
    from langgraph.constants import END, START, Send
    from langgraph.graph import StateGraph

    def classify_node(state: RouterState):
        result = classify_query(state["query"], router_model)
        return {"tasks": [task.model_dump() for task in result.tasks]}

    def route_tasks(state: RouterState):
        if not state.get("tasks"):
            return ["aggregate"]
        return [Send("worker", {"task": task, "task_id": str(index)}) for index, task in enumerate(state["tasks"], 1)]

    def worker_node(state, runtime):
        task = state["task"]
        agent = specialist_agents.get(task["intent"])
        runtime_context = getattr(runtime, "context", {}) or {}
        context = runtime_context if isinstance(runtime_context, dict) else vars(runtime_context)
        if task["intent"] == "logistics" and task.get("order_id") in LOGISTICS:
            result = execute_local_task(task, context)
        elif agent is None or isinstance(agent, LocalAgent):
            result = execute_local_task(task, context)
        else:
            response = agent.invoke(
                {"messages": [{
                    "role": "user",
                    "content": f"任务：{task['query']}\n结构化参数：{task}",
                }]},
                context=runtime_context,
            )
            result = {"intent": task["intent"], "data": response}
        return {"results": [result]}

    def aggregate_node(state: RouterState):
        if answer_model is None:
            return {"final_answer": _format_answer(state["query"], state.get("results", []))}
        prompt = f"{ANSWER_SYSTEM}\n用户问题：{state['query']}\n专业结果：{state.get('results', [])}"
        answer = answer_model.invoke(prompt)
        return {"final_answer": getattr(answer, "content", str(answer))}

    builder = StateGraph(RouterState, context_schema=UserContext)
    builder.add_node("classify", classify_node)
    builder.add_node("worker", worker_node)
    builder.add_node("aggregate", aggregate_node)
    builder.add_edge(START, "classify")
    builder.add_conditional_edges("classify", route_tasks, ["worker", "aggregate"])
    builder.add_edge("worker", "aggregate")
    builder.add_edge("aggregate", END)
    return builder.compile(checkpointer=checkpointer)


def build_workflow(use_model: bool = True):
    router_model = answer_model = None
    if use_model:
        try:
            router_model, answer_model = init_models()
        except (ImportError, RuntimeError, ValueError):
            router_model = answer_model = None
    try:
        from langgraph.checkpoint.memory import InMemorySaver
        checkpointer = InMemorySaver()
    except ImportError:
        checkpointer = None
    specialist_agents = create_specialist_agents(answer_model)
    if checkpointer is not None:
        return _build_langgraph(router_model, answer_model, specialist_agents, checkpointer)
    return None


async def build_workflow_async(use_model: bool = True):
    router_model = answer_model = None
    if use_model:
        try:
            router_model, answer_model = init_models()
        except (ImportError, RuntimeError, ValueError):
            router_model = answer_model = None
    logistics_tools = []
    if answer_model is not None:
        try:
            from .mcp_client import load_logistics_tools
            logistics_tools = await load_logistics_tools()
        except (ImportError, RuntimeError, OSError):
            logistics_tools = []
    try:
        from langgraph.checkpoint.memory import InMemorySaver
        checkpointer = InMemorySaver()
    except ImportError:
        checkpointer = None
    specialist_agents = create_specialist_agents(answer_model, logistics_tools)
    if checkpointer is not None:
        return _build_langgraph(router_model, answer_model, specialist_agents, checkpointer)
    return None


def run_query(
    query: str,
    user_id: str = "U001",
    role: str = "customer",
    membership: str = "VIP",
    thread_id: str = "default",
    workflow=None,
) -> dict:
    reset_model_calls()
    context = {"user_id": user_id, "role": role, "membership": membership}
    runtime_context = UserContext(user_id=user_id, role=role, membership=membership)
    if workflow is None:
        classification = classify_local(query)
        tasks = [task.model_dump() for task in classification.tasks]
        results = [execute_local_task(task, context) for task in tasks]
        return {
            "thread_id": thread_id,
            "tasks": tasks,
            "results": results,
            "final_answer": _format_answer(query, results),
        }
    config = {"configurable": {"thread_id": thread_id}}
    try:
        return workflow.invoke(
            {"query": query, "request_id": str(uuid.uuid4()), "messages": [{"role": "user", "content": query}]},
            config=config,
            context=runtime_context,
        )
    except Exception as error:
        if not _is_model_service_error(error):
            raise
        classification = classify_local(query)
        tasks = [task.model_dump() for task in classification.tasks]
        results = [execute_local_task(task, context) for task in tasks]
        return {
            "thread_id": thread_id,
            "tasks": tasks,
            "results": results,
            "final_answer": _format_answer(query, results),
            "fallback": "模型服务不可用，已使用本地规则完成本次演示。",
        }


def stream_query(query: str, **kwargs):
    workflow = kwargs.pop("workflow", None)
    if workflow is None:
        result = run_query(query, **kwargs)
        yield {"custom": {"event": "complete"}}
        yield {"updates": {"aggregate": result}}
        return
    config = {"configurable": {"thread_id": kwargs.pop("thread_id", "default")}}
    context = {
        "user_id": kwargs.pop("user_id", "U001"),
        "role": kwargs.pop("role", "customer"),
        "membership": kwargs.pop("membership", "VIP"),
    }
    yield from workflow.stream(
        {"query": query, "messages": [{"role": "user", "content": query}]},
        config=config,
        context=context,
        stream_mode=["updates", "custom"],
    )
