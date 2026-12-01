from contextvars import ContextVar

model_calls: ContextVar[int] = ContextVar("model_calls", default=0)
MAX_MODEL_CALLS = 8

try:
    from langchain.agents.middleware import wrap_model_call, wrap_tool_call
except ImportError:
    def wrap_model_call(func):
        return func

    def wrap_tool_call(func):
        return func


@wrap_model_call
def monitor_model(request, handler):
    count = model_calls.get() + 1
    model_calls.set(count)
    if count > MAX_MODEL_CALLS:
        raise RuntimeError("模型调用次数超过本次请求限制")
    return handler(request)


@wrap_tool_call
def handle_tool_error(request, handler):
    try:
        return handler(request)
    except Exception as exc:
        try:
            from langchain.messages import ToolMessage
            tool_call = getattr(request, "tool_call", {}) or {}
            return ToolMessage(
                content=f"工具执行失败: {exc}",
                tool_call_id=tool_call.get("id", "unknown"),
            )
        except ImportError:
            return {"ok": False, "error": f"工具执行失败: {exc}"}


def reset_model_calls() -> None:
    model_calls.set(0)


MIDDLEWARE = [monitor_model, handle_tool_error]
