import asyncio
import sys
from pathlib import Path
from mcp import ClientSession, MCPError, StdioServerParameters
from mcp.client.stdio import stdio_client

sys.path.append(str(Path(__file__).resolve().parent.parent))
from llm import chat

LIVE_SERVER_SCRIPT = str(Path(__file__).resolve().parent / "live_mcp_server.py")

async def run_live_mcp_diagnostics():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[LIVE_SERVER_SCRIPT],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. Discovery доступных live-инструментов
            tools = await session.list_tools()
            print("=== 1. Connected to Live Containerlab MCP Server ===")
            print("Available tools:", [t.name for t in tools.tools])

            # 2. Получаем список живых маршрутизаторов
            routers_res = await session.call_tool("list_live_routers", {})
            print("Live routers:", routers_res.content[0].text)

            # 3. Опрашиваем OSPF и BGP на r1 и r2 через MCP
            collected_data = []
            for rtr in ("r1", "r2"):
                ospf = await session.call_tool("get_live_ospf", {"router": rtr})
                bgp = await session.call_tool("get_live_bgp", {"router": rtr})
                block = (
                    f"=== {rtr} (OSPF) ===\n{ospf.content[0].text}\n"
                    f"=== {rtr} (BGP) ===\n{bgp.content[0].text}"
                )
                print(f"\n{block}")
                collected_data.append(block)

            # 4. Проверка защиты MCP-сервера на неизвестном устройстве
            print("\n=== 2. Testing MCP Guardrail on unauthorized router ===")
            try:
                bad = await session.call_tool("get_live_bgp", {"router": "core-prod-99"})
                print("Server blocked request (is_error=" + str(bad.is_error) + "):", bad.content[0].text)
            except MCPError as err:
                print("Blocked by MCPError:", err)

            # 5. Передаём живые данные с MCP-сервера в локальную Ollama
            print("\n=== 3. AI Synthesis from Live MCP Telemetry ===")
            prompt = (
                "You are a senior network engineer. Based ONLY on this live MCP tool output from r1 and r2:\n"
                "1. Is OSPF neighbor Full?\n"
                "2. Why is BGP not Established?\n\n"
                + "\n\n".join(collected_data)
            )
            print(chat(prompt, temperature=0.0, max_tokens=200))

if __name__ == "__main__":
    asyncio.run(run_live_mcp_diagnostics())
