import asyncio
import sys
from pathlib import Path
from mcp import ClientSession, MCPError, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER_SCRIPT = str(Path(__file__).resolve().parent / "netops_server.py")

async def main():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[SERVER_SCRIPT],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. Discovery: список инструментов сервера
            tools_resp = await session.list_tools()
            print("=== Discovered MCP Tools ===")
            for t in tools_resp.tools:
                print(f" - {t.name}: {t.description}")

            # 2. Чтение MCP Resource (standards://hardening)
            res = await session.read_resource("standards://hardening")
            print("\n=== Read MCP Resource (standards://hardening) ===")
            print(list(res)[0].content)

            # 3. Вызов разрешённого tool
            print("\n=== Call Tool: get_bgp_summary('edge-rtr-02') ===")
            ok_call = await session.call_tool("get_bgp_summary", {"device": "edge-rtr-02"})
            print(ok_call.content[0].text)

            # 4. Проверка Guardrail: попытка вызвать tool для неизвестного устройства
            print("\n=== Call Tool (Guardrail Test): get_bgp_summary('unknown-sw-99') ===")
            try:
                bad_call = await session.call_tool("get_bgp_summary", {"device": "unknown-sw-99"})
                print("Server response (is_error=" + str(bad_call.is_error) + "):", bad_call.content[0].text)
            except MCPError as err:
                print("Blocked by MCP Protocol Error:", err)

if __name__ == "__main__":
    asyncio.run(main())
