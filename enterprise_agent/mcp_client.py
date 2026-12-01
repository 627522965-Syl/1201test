import sys
from pathlib import Path


def mcp_server_config() -> dict:
    server = Path(__file__).parent / "mcp_servers" / "logistics_server.py"
    return {
        "logistics": {
            "transport": "stdio",
            "command": sys.executable,
            "args": [str(server)],
        }
    }


async def load_logistics_tools():
    from langchain_mcp_adapters.client import MultiServerMCPClient

    client = MultiServerMCPClient(mcp_server_config())
    return await client.get_tools()
