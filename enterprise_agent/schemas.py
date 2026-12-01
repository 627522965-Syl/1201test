from operator import add
from dataclasses import dataclass
from typing import Annotated, Literal, TypedDict

from pydantic import BaseModel, Field

try:
    from langchain.messages import AnyMessage
    from langgraph.graph.message import add_messages
except ImportError:
    AnyMessage = object

    def add_messages(left, right):
        return [*left, *right]

IntentType = Literal["product", "inventory", "order", "logistics", "membership", "policy", "other"]


class Task(BaseModel):
    intent: IntentType
    query: str
    order_id: str | None = None
    product_id: str | None = None
    product_name: str | None = None
    policy_type: str | None = None


class ClassificationResult(BaseModel):
    tasks: list[Task] = Field(description="用户请求拆分得到的独立业务任务")


@dataclass
class UserContext:
    user_id: str
    role: str = "customer"
    membership: str = "normal"


class RouterState(TypedDict, total=False):
    query: str
    request_id: str
    messages: Annotated[list[AnyMessage], add_messages]
    tasks: list[dict]
    results: Annotated[list[dict], add]
    final_answer: str


class WorkerState(TypedDict):
    task: dict
    task_id: str
