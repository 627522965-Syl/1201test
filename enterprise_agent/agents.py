from .middleware import MIDDLEWARE
from .prompts import ANSWER_SYSTEM
from .schemas import UserContext
from .tools import KNOWLEDGE_TOOLS, ORDER_TOOLS, PRODUCT_TOOLS


class LocalAgent:
    def __init__(self, name: str):
        self.name = name

    def invoke(self, payload: dict, config=None, context=None):
        return {"messages": [], "output": {"agent": self.name, "payload": payload}}


def create_specialist_agents(model, logistics_tools=None):
    if model is None:
        return {
            "product": LocalAgent("product"),
            "inventory": LocalAgent("inventory"),
            "order": LocalAgent("order"),
            "logistics": LocalAgent("logistics"),
            "membership": LocalAgent("knowledge"),
            "policy": LocalAgent("knowledge"),
        }
    try:
        from langchain.agents import create_agent
    except ImportError:
        return {
            "product": LocalAgent("product"),
            "inventory": LocalAgent("inventory"),
            "order": LocalAgent("order"),
            "logistics": LocalAgent("logistics"),
            "membership": LocalAgent("knowledge"),
            "policy": LocalAgent("knowledge"),
        }

    order_tools = [*ORDER_TOOLS, *(logistics_tools or [])]
    product_agent = create_agent(
        model=model,
        tools=PRODUCT_TOOLS,
        system_prompt="你是商品 Agent，只处理商品信息和价格。",
        middleware=MIDDLEWARE,
        context_schema=UserContext,
    )
    inventory_agent = create_agent(
        model=model,
        tools=PRODUCT_TOOLS,
        system_prompt="你是库存 Agent，只处理库存查询。",
        middleware=MIDDLEWARE,
        context_schema=UserContext,
    )
    order_agent = create_agent(
        model=model,
        tools=order_tools,
        system_prompt="你是订单 Agent，先校验用户权限，再处理订单和物流。",
        middleware=MIDDLEWARE,
        context_schema=UserContext,
    )
    knowledge_agent = create_agent(
        model=model,
        tools=KNOWLEDGE_TOOLS,
        system_prompt=ANSWER_SYSTEM,
        middleware=MIDDLEWARE,
        context_schema=UserContext,
    )
    return {
        "product": product_agent,
        "inventory": inventory_agent,
        "order": order_agent,
        "logistics": order_agent,
        "membership": knowledge_agent,
        "policy": knowledge_agent,
    }
