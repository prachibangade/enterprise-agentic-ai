"""MCP client: starts the server and loads its tools as LangChain tools."""
import os
import sys
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient

BASE_DIR = Path(__file__).resolve().parent.parent


async def load_mcp_tools():
    client = MultiServerMCPClient({
        "enterprise": {
            "command": sys.executable,
            "args": ["-m", "mcp_tools.server"],
            "transport": "stdio",
            "cwd": str(BASE_DIR),
            "env": {**os.environ, "PYTHONPATH": str(BASE_DIR)},
        }
    })
    return await client.get_tools()
