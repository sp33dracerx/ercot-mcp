"""Optional actual MCP public listing check; no mocked upstream response."""
import argparse,asyncio,json,os,sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

async def main(evidence):
    env={k:v for k,v in os.environ.items() if k.upper() in {'HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','NO_PROXY','SSL_CERT_FILE','SSL_CERT_DIR'}}
    script=Path(__file__).resolve().parents[1]/'server.py'
    async with stdio_client(StdioServerParameters(command=sys.executable,args=[str(script)],env=env)) as (r,w):
        async with ClientSession(r,w) as session:
            await session.initialize()
            result=await session.call_tool('list_report_files',{'report_type_id':15933,'limit':2})
            if result.isError:raise RuntimeError(str(result.content))
            data=result.structuredContent
            if data is None:data=json.loads(next(x.text for x in result.content if x.type=='text'))
            files=data['data']['files'];assert 1<=len(files)<=2
            for f in files:
                ident=str(f['DocID']);assert ident.isascii() and ident.isdigit() and len(ident)<=20
                assert str(f['ReportTypeID'])=='15933'
                assert f['download_url']=='https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId='+ident
            bad=await session.call_tool('list_report_files',{'report_type_id':15933,'limit':True});assert bad.isError
            if evidence:Path(evidence).write_text(json.dumps(data,indent=2)+'\n')
            print('PASS live MCP Public GIS listing',len(files),'eligible files;strict invalid limit rejected')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--evidence');args=p.parse_args();asyncio.run(main(args.evidence))
