"""Optional real stdio MCP upstream check; never mocked integration evidence."""
import argparse,asyncio,json,os,re,sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
async def main(evidence_path):
 env={k:v for k,v in os.environ.items() if k.upper() in {'HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','NO_PROXY','SSL_CERT_FILE','SSL_CERT_DIR'}}
 server=Path(__file__).resolve().parents[1]/'server.py'
 async with stdio_client(StdioServerParameters(command=sys.executable,args=[str(server)],env=env)) as (r,w):
  async with ClientSession(r,w) as session:
   await session.initialize();names={x.name for x in (await session.list_tools()).tools};assert len(names)==17 and 'get_intra_hour_wind_forecasts' in names
   result=await session.call_tool('get_intra_hour_wind_forecasts',{'limit':5})
   if result.isError:raise RuntimeError('Live wind forecast MCP call failed: '+str(result.content))
   data=result.structuredContent
   if data is None:data=json.loads(next(c.text for c in result.content if c.type=='text'))
   assert data['data']['total_rows']>=1 and data['data']['returned_rows']==min(5,data['data']['total_rows'])
   assert data['measurement_at'] is None and data['units'] is None
   assert data['sha256']==data['data']['sha256']
   assert str(data['document']['ReportTypeID'])=='16554'
   bad=await session.call_tool('get_intra_hour_wind_forecasts',{'doc_id':'../secret'});assert bad.isError
   if evidence_path:Path(evidence_path).write_text(json.dumps(data,indent=2)+'\n')
   print('PASS live MCP wind forecast file',data['document']['DocID'],data['data']['total_rows'],'validated rows;',data['data']['returned_rows'],'returned;17tools and explicit invalid input error')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--evidence');a=p.parse_args();asyncio.run(main(a.evidence))
