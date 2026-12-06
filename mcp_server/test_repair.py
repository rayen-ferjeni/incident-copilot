import asyncio
import os
import sys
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
            for incident in ("db_stop", "rm -rf /"):
                result = await session.call_tool("apply_fix", {"incident": incident})
                print(f"\n--- apply_fix {incident!r}\n{result.content[0].text}")


asyncio.run(main())