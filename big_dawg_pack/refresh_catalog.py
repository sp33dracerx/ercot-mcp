"""Rebuild the public-audience EMIL snapshot and check known dashboard feeds."""
import datetime as dt, hashlib, json
from pathlib import Path
import httpx
ROOT=Path(__file__).resolve().parent
URL='https://www.ercot.com/api/1/services/read/common/all-emil-items-search.json'

def normalize(data):
    if not isinstance(data,list):raise ValueError('Expected catalog array')
    out=[]
    for x in data:
        a=x.get('audience_o',{}).get('item',[]);a=a if isinstance(a,list) else [a]
        if not any(v.get('key')=='Public' for v in a):continue
        ident=x.get('emilId_s')
        if not ident:continue
        out.append({'id':ident,'name':x.get('productName_s'),'description':x.get('productDescription_s'),
            'report_type_id':x.get('reportTypeId_i'),'classification':x.get('securityClassification_s'),
            'status':x.get('status_s'),'updated':x.get('lastUpdatedDate_dt'),'history_url':x.get('dataPortalUrl_s'),
            'detail_url':'https://www.ercot.com/mp/data-products/data-product-details?id='+ident,'audience':'Public'})
    if not out:raise ValueError('Empty public snapshot; refusing replacement')
    return out

def bounded_get(c,url,cap=50_000_000):
    with c.stream('GET',url) as r:
        r.raise_for_status();data=bytearray()
        for chunk in r.iter_bytes():
            if len(data)+len(chunk)>cap:raise ValueError('Response exceeds configured size cap')
            data.extend(chunk)
        return bytes(data)

def main():
    verification=json.loads((ROOT/'verification.json').read_text())
    with httpx.Client(timeout=30,follow_redirects=False) as c:
        raw=bounded_get(c,URL);all_rows=json.loads(raw);rows=normalize(all_rows)
        checks=[]
        for old in verification['dashboards']:
            result={'name':old['name'],'url':old['url'],'checked_at_utc':dt.datetime.now(dt.timezone.utc).isoformat()}
            try:
                b=bounded_get(c,old['url'],8_000_000);v=json.loads(b)
                result.update(http_status=200,json_type=type(v).__name__,bytes=len(b))
            except httpx.HTTPStatusError as e:result.update(error='HTTPStatusError',http_status=e.response.status_code)
            except (httpx.HTTPError,ValueError) as e:result.update(error=type(e).__name__)
            checks.append(result)
    result={'emil':{'source_url':URL,'records':len(all_rows),'public_audience_records_retained':len(rows),
        'sha256':hashlib.sha256(raw).hexdigest(),'hash_note':'Original website index before public filtering',
        'retrieved_at_utc':dt.datetime.now(dt.timezone.utc).isoformat()},'dashboards':checks}
    # Fetch/validate everything before replacing either saved file.
    for filename,value in [('emil_catalog.json',rows),('verification.json',result)]:
        tmp=ROOT/(filename+'.tmp');tmp.write_text(json.dumps(value,indent=2));tmp.replace(ROOT/filename)
    print(f'Retained {len(rows)} public-audience metadata records')
if __name__=='__main__':main()
