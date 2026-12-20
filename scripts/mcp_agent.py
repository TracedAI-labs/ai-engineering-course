"""Run the rebooking agent on tools discovered from the MCP server (calls the model)."""
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fastmcp.client.transports import StdioTransport  # noqa: E402
from langchain.mcp import MCPAdapter  # noqa: E402

from app.agent import build_graph  # noqa: E402

REQUEST = (
    "PP214 from Lisbon to Amsterdam on 21 December was cancelled, booking PPX7Q2. "
    "Please move me to PP230, seat 12A. Yes, I confirm."
)


async def main() -> None:
    server = StdioTransport(sys.executable, [str(ROOT / "mcp_server" / "server.py")])
    async with MCPAdapter(server) as adapter:  # one server process for the whole run
        tools = await adapter.list_tools()
        for tool in tools:
            print(f"{tool.name}: {tool.description}")
        graph = build_graph(tools)
        result = await graph.ainvoke({"messages": [("user", REQUEST)], "turns": 0})
        print(f"\nAGENT -> {result['messages'][-1].text}")


if __name__ == "__main__":
    asyncio.run(main())
