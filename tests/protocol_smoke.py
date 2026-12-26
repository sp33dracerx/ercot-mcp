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
            assert names == {'get_supply_demand', 'get_fuel_mix', 'list_public_reports', 'get_public_report', 'ercot_connection_status', 'search_data_catalog', 'list_dashboard_feeds', 'get_dashboard', 'list_report_files', 'get_settlement_point_prices', 'get_resource_outage_capacity', 'get_transmission_interconnection_costs', 'get_wind_power_actuals', 'get_solar_power_actuals', 'get_intra_hour_solar_forecasts', 'get_intra_hour_wind_forecasts','get_storage_report_provenance'}, names
            result = await session.call_tool('ercot_connection_status', {})
            assert not result.isError, result
            bad = await session.call_tool('get_public_report', {'report_path': '../secret'})
            assert bad.isError, bad
            invalid = await session.call_tool('get_settlement_point_prices', {'doc_id': '../secret'})
            assert invalid.isError, invalid
            for arguments in [{'limit':True},{'limit':1.0},{'limit':1.5},{'limit':'5'},{'doc_id':0},{'doc_id':None},{'doc_id':False},{'doc_id':[]}]:
                rejected=await session.call_tool('get_settlement_point_prices',arguments)
                assert rejected.isError,rejected
            outage = await session.call_tool('get_resource_outage_capacity', {'doc_id': '../secret'})
            assert outage.isError, outage
            for arguments in [{'limit':True},{'limit':1.0},{'limit':1.5},{'limit':'5'},{'doc_id':0},{'doc_id':None},{'doc_id':False},{'doc_id':[]}]:
                rejected=await session.call_tool('get_resource_outage_capacity',arguments)
                assert rejected.isError,rejected
            cost = await session.call_tool('get_transmission_interconnection_costs', {'doc_id': '../secret'})
            assert cost.isError, cost
            invalid_limit = await session.call_tool('get_transmission_interconnection_costs', {'limit': True})
            assert invalid_limit.isError, invalid_limit
            fractional_limit = await session.call_tool('get_transmission_interconnection_costs', {'limit': 1.5})
            assert fractional_limit.isError, fractional_limit
            for arguments in [{'doc_id':'../secret'},{'doc_id':'１２３'},{'limit':True},{'limit':1.5}]:
                rejected=await session.call_tool('get_wind_power_actuals',arguments)
                assert rejected.isError,rejected
            for arguments in [{'doc_id':'../secret'},{'doc_id':'１２３'},{'limit':True},{'limit':1.5}]:
                rejected=await session.call_tool('get_solar_power_actuals',arguments)
                assert rejected.isError,rejected
            for arguments in [{'doc_id':'../secret'},{'doc_id':'１２３'},{'limit':True},{'limit':1.5}]:
                rejected=await session.call_tool('get_intra_hour_solar_forecasts',arguments)
                assert rejected.isError,rejected
            for arguments in [{'doc_id':'../secret'},{'doc_id':'１２３'},{'limit':True},{'limit':1.5}]:
                rejected=await session.call_tool('get_intra_hour_wind_forecasts',arguments)
                assert rejected.isError,rejected
            for arguments in [{'doc_id':'../secret'},{'doc_id':'１２３'},{'doc_id':True}]:
                rejected=await session.call_tool('get_storage_report_provenance',arguments)
                assert rejected.isError,rejected
            for arguments in [{'report_type_id':15933,'limit':True},{'report_type_id':15933,'limit':1.5},{'report_type_id':'15933'}]:
                rejected=await session.call_tool('list_report_files',arguments)
                assert rejected.isError,rejected
            print('PASS: MCP initialize, seventeen tools discovered, status call, invalid-path tool errors.')

asyncio.run(main())
