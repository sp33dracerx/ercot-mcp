"""Optional actual MCP storage call. Never mocked integration evidence."""
import argparse, asyncio, json, os, sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main(evidence):
    env={k:v for k,v in os.environ.items() if k.upper() in {'HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','NO_PROXY','SSL_CERT_FILE','SSL_CERT_DIR'}}
    script=Path(__file__).resolve().parents[1]/'server.py'
    async with stdio_client(StdioServerParameters(command=sys.executable,args=[str(script)],env=env)) as (r,w):
        async with ClientSession(r,w) as session:
            await session.initialize()
            names={t.name for t in (await session.list_tools()).tools}
            assert len(names)==17 and 'get_storage_report_provenance' in names
            result=await session.call_tool('get_storage_report_provenance',{})
            if result.isError:raise RuntimeError(str(result.content))
            data=result.structuredContent
            if data is None:data=json.loads(next(x.text for x in result.content if x.type=='text'))
            assert data['parse_status']=='unparsed' and data['format']=='pdf'
            assert data['report_date'] is None and data['measurement_at'] is None
            assert data['document']['SecurityStatus']=='P' and str(data['document']['ReportTypeID'])=='23794'
            assert 8<=data['bytes']<=2_000_000 and len(data['sha256'])==64 and len(data['catalog_sha256'])==64
            bad=await session.call_tool('get_storage_report_provenance',{'doc_id':'../secret'});assert bad.isError
            if evidence:Path(evidence).write_text(json.dumps(data,indent=2)+'\n')
            print('PASS live MCP storage PDF provenance',data['document']['DocID'],data['bytes'],'bytes;17tools;explicit unparsed status')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--evidence');args=parser.parse_args();asyncio.run(main(args.evidence))
