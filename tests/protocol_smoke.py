"""Real MCP stdio handshake, tool discovery and tool call, no upstream needed."""
import asyncio
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    script = Path(__file__).resolve().parents[1] / 'server.py'
    async with stdio_client(StdioServerParameters(command=sys.executable, args=[str(script)])) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            names = {t.name for t in (await session.list_tools()).tools}
            assert names == {'get_supply_demand', 'get_fuel_mix', 'list_public_reports', 'get_public_report', 'ercot_connection_status', 'search_data_catalog', 'list_dashboard_feeds', 'get_dashboard', 'list_report_files', 'get_settlement_point_prices', 'get_resource_outage_capacity'}, names
            result = await session.call_tool('ercot_connection_status', {})
            assert not result.isError, result
            bad = await session.call_tool('get_public_report', {'report_path': '../secret'})
            assert bad.isError, bad
            invalid = await session.call_tool('get_settlement_point_prices', {'doc_id': '../secret'})
            assert invalid.isError, invalid
            outage = await session.call_tool('get_resource_outage_capacity', {'doc_id': '../secret'})
            assert outage.isError, outage
            print('PASS: MCP initialize, eleven tools discovered, status call, invalid-path tool errors.')

asyncio.run(main())
