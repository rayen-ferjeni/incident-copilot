import asyncio
import sys
import os
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = str(Path(__file__).with_name("server.py"))


async def main():
    params = StdioServerParameters(
    command=sys.executable, args=[SERVER], env=dict(os.environ))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Outils :", [t.name for t in tools.tools])
            for name, args in (("service_status", {}), ("check_health", {}),
                               ("service_logs", {"service": "api"}),
                               ("service_logs", {"service": "autre"})):
                result = await session.call_tool(name, args)
                print(f"\n--- {name} {args}\n{result.content[0].text}")


asyncio.run(main())