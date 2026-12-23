"""Optional live MCP outage check. Performs public network reads, not mocked tests."""
import argparse,asyncio,json,os,sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
async def main(evidence_path):
    # The SDK's minimal subprocess environment omits proxy configuration.
    # Preserve configured network settings without logging their values.
    env={k:v for k,v in os.environ.items() if k.upper() in {
        'HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','NO_PROXY','SSL_CERT_FILE','SSL_CERT_DIR'}}
    server=Path(__file__).resolve().parents[1]/'server.py'
    async with stdio_client(StdioServerParameters(command=sys.executable,args=[str(server)],env=env)) as (r,w):
        async with ClientSession(r,w) as session:
            await session.initialize()
            result=await session.call_tool('get_resource_outage_capacity',{'limit':5})
            if result.isError:raise RuntimeError('Live MCP outage call failed; inspect the tool error')
            data=result.structuredContent
            if data is None:
                data=json.loads(next(c.text for c in result.content if c.type=='text'))
            assert data['data']['returned_rows']==5 and data['data']['total_rows']>=5
            evidence={k:v for k,v in data.items() if k!='data'}
            evidence['parsed']={k:v for k,v in data['data'].items() if k!='rows'}
            if evidence_path:Path(evidence_path).write_text(json.dumps(evidence,indent=2))
            print('PASS: live MCP outage file',data['document']['DocID'],
                  data['data']['total_rows'],'validated rows;',data['data']['returned_rows'],'returned')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--evidence');args=parser.parse_args()
    asyncio.run(main(args.evidence))
