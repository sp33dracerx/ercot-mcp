import io,sys,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
import httpx
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
import price_report as prices
HEADER=','.join(prices.COLUMNS)+'\n'
ROW='12/11/2026,9,1,TEST_RN,RN,-1.13,N\n'
def packed(text,name='prices.csv',extra=False):
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr(name,text)
  if extra:z.writestr('second.csv',text)
 return b.getvalue()
class ParserTests(unittest.TestCase):
 def test_zip_and_plain_preserve_negative_prices(self):
  for data in [(HEADER+ROW).encode(),packed(HEADER+ROW)]:
   r=prices.parse_prices(data,5);self.assertEqual(r['rows'][0]['SettlementPointPrice'],'-1.13');self.assertEqual(r['rows'][0]['DeliveryHour'],'9')
 def test_row_limit_reports_truncation_and_checks_tail(self):
  r=prices.parse_prices(packed(HEADER+ROW*2),1)
  self.assertEqual((r['total_rows'],r['returned_rows'],r['truncated']),(2,1,True))
  with self.assertRaises(ValueError):prices.parse_prices(packed(HEADER+ROW+'bad,row\n'),1)
 def test_archive_boundaries(self):
  for blob in [packed(HEADER+ROW,'../prices.csv'),packed(HEADER+ROW,'/prices.csv'),packed(HEADER+ROW,'file.xml'),packed(HEADER+ROW,extra=True),b'PKbroken']:
   with self.assertRaises(ValueError):prices.parse_prices(blob,5)
 def test_download_and_decompression_caps(self):
  with patch.object(prices,'MAX_DOWNLOAD',10):
   with self.assertRaises(ValueError):prices.parse_prices((HEADER+ROW).encode(),5)
  with patch.object(prices,'MAX_CSV',10):
   with self.assertRaises(ValueError):prices.parse_prices(packed(HEADER+ROW),5)
 def test_invalid_schemas_values_and_empty_rows(self):
  for text in ['<html>blocked</html>',HEADER,HEADER.replace('DSTFlag','Unknown')+ROW,HEADER+ROW.replace('-1.13','NaN'),HEADER+ROW.replace(',9,1,',',25,1,'),HEADER+ROW.replace(',N\n',',?\n'),HEADER+ROW.replace('12/11/2026','99/99/2026')]:
   with self.assertRaises(ValueError):prices.parse_prices(text.encode(),5)
 def test_row_cap(self):
  with patch.object(prices,'MAX_ROWS',1):
   with self.assertRaises(ValueError):prices.parse_prices(packed(HEADER+ROW*2),5)
 def test_bad_limits(self):
  for limit in [0,1001,True]:
   with self.assertRaises(ValueError):prices.parse_prices((HEADER+ROW).encode(),limit)
class ToolTests(unittest.IsolatedAsyncioTestCase):
 def transport(self,status='P',download_status=200):
  self.calls=[]
  def handler(r):
   self.calls.append(str(r.url))
   if r.url.path.endswith('IceDocListJsonWS'):
    return httpx.Response(200,json={'ListDocsByRptTypeRes':{'DocumentList':[{'Document':{'DocID':'123','SecurityStatus':status,'ReportTypeID':'12301','FriendlyName':'SPP_csv','PublishDate':'2026-12-11T08:17:00-06:00'}}]}})
   return httpx.Response(download_status,content=packed(HEADER+ROW))
  return server.ErcotClient(httpx.MockTransport(handler))
 async def test_public_download_with_hash_and_provenance(self):
  with patch.object(server,'client',self.transport()):
   r=await server.get_settlement_point_prices('123',5)
   self.assertEqual(r['data']['total_rows'],1);self.assertEqual(len(r['sha256']),64)
   self.assertEqual(r['published_at'],'2026-12-11T08:17:00-06:00')
 async def test_nonpublic_and_unlisted_ids_never_downloaded(self):
  for status,ident in [('S','123'),('P','456')]:
   with patch.object(server,'client',self.transport(status)):
    with self.assertRaises(ValueError):await server.get_settlement_point_prices(ident)
    self.assertEqual(len(self.calls),1)
 async def test_arbitrary_url_rejected_before_network(self):
  with patch.object(server,'client',self.transport()):
   with self.assertRaises(ValueError):await server.get_settlement_point_prices('https://example.org')
   self.assertEqual(self.calls,[])
 async def test_upstream_download_error(self):
  with patch.object(server,'client',self.transport(download_status=403)):
   with self.assertRaisesRegex(ValueError,'HTTP 403'):await server.get_settlement_point_prices()
if __name__=='__main__':unittest.main()
