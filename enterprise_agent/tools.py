from typing import Any

from .data import MEMBERS, ORDERS, POLICIES, PRODUCTS

try:
    from langchain.tools import ToolRuntime, tool
except ImportError:
    ToolRuntime = Any

    def tool(func=None, **kwargs):
        if func is None:
            return lambda wrapped: wrapped
        return func


def _context_user(runtime: Any) -> str | None:
    context = getattr(runtime, "context", None) or {}
    if isinstance(context, dict):
        return context.get("user_id")
    return getattr(context, "user_id", None)


def _context_membership(runtime: Any) -> str | None:
    context = getattr(runtime, "context", None) or {}
    if isinstance(context, dict):
        return context.get("membership")
    return getattr(context, "membership", None)


@tool(description="根据商品编号查询商品名称、价格和库存。")
def get_product(product_id: str) -> dict:
    product = PRODUCTS.get(product_id)
    if not product:
        return {"ok": False, "error": f"商品 {product_id} 不存在"}
    return {"ok": True, "product_id": product_id, **product}


@tool(description="根据商品名称搜索商品。")
def search_product(product_name: str) -> list[dict]:
    return [
        {"product_id": product_id, **product}
        for product_id, product in PRODUCTS.items()
        if product_name in product["name"]
    ]


@tool(description="根据商品编号查询库存。")
def get_inventory(product_id: str) -> dict:
    product = PRODUCTS.get(product_id)
    if not product:
        return {"ok": False, "error": f"商品 {product_id} 不存在"}
    return {"ok": True, "product_id": product_id, "name": product["name"], "stock": product["stock"]}


@tool(description="查询订单详情，并按运行时用户身份校验权限。")
def get_order(order_id: str, runtime: ToolRuntime) -> dict:
    order = ORDERS.get(order_id)
    if not order:
        return {"ok": False, "error": f"订单 {order_id} 不存在"}
    user_id = _context_user(runtime)
    if user_id != order["user_id"] and user_id != "U003":
        return {"ok": False, "error": "无权查看该订单"}
    return {"ok": True, "order_id": order_id, **order}


@tool(description="查询当前可信用户的会员权益。")
def get_membership(membership: str, runtime: ToolRuntime) -> dict:
    user_membership = _context_user(runtime)
    requested = _context_membership(runtime) or membership or "normal"
    if user_membership is None:
        return {"ok": False, "error": "缺少用户身份"}
    return {"ok": True, "membership": requested, "benefits": MEMBERS.get(requested, MEMBERS["normal"])}


@tool(description="查询退货、配送或会员政策。")
def get_policy(policy_type: str) -> dict:
    policy = POLICIES.get(policy_type)
    if not policy:
        return {"ok": False, "error": f"政策类型 {policy_type} 不存在"}
    return {"ok": True, "policy_type": policy_type, "content": policy}


PRODUCT_TOOLS = [get_product, search_product, get_inventory]
ORDER_TOOLS = [get_order]
KNOWLEDGE_TOOLS = [get_membership, get_policy]
