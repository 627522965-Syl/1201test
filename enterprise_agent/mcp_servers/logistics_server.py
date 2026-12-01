import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from enterprise_agent.data import LOGISTICS

try:
    from fastmcp import FastMCP
except ImportError:
    FastMCP = None


if FastMCP:
    mcp = FastMCP("logistics")

    @mcp.tool()
    def get_logistics(order_id: str) -> dict:
        record = LOGISTICS.get(order_id)
        if not record:
            return {"ok": False, "error": f"订单 {order_id} 暂无物流记录"}
        return {"ok": True, "order_id": order_id, **record}
else:
    class LocalMCP:
        def run(self):
            raise RuntimeError("请安装 fastmcp 后启动物流 MCP Server")

    mcp = LocalMCP()


if __name__ == "__main__":
    mcp.run(transport="stdio", show_banner=False)
