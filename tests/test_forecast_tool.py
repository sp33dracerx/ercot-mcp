"""Offline public-gate and bounded-download tests; not live integration."""
import unittest
from unittest.mock import patch,AsyncMock
import httpx
import server
from test_forecast_report import HEADER,ROW,packed
def book():return packed((HEADER+ROW).encode())
from test_stream_buffer import Stream,MeasuredBuffer
class ForecastToolTests(unittest.IsolatedAsyncioTestCase):
 def client(self,security='P',report='21812',ident='123',name='INTRAHRSOLARFCASTNP4752_csv',extension='zip',status=200,stream=None):
  self.calls=[]
  def handle(request):
   self.calls.append(str(request.url))
   if request.url.path.endswith('IceDocListJsonWS'):return httpx.Response(200,json={'ListDocsByRptTypeRes':{'DocumentList':[{'Document':{'SecurityStatus':security,'DocID':ident,'ReportTypeID':report,'FriendlyName':name,'Extension':extension,'PublishDate':'2026-12-01T14:23:56-06:00'}}]}})
   return httpx.Response(status,stream=stream) if stream is not None else httpx.Response(status,content=book())
  return server.ErcotClient(httpx.MockTransport(handle))
 async def test_exact_provenance_and_raw_time_separate_from_publication(self):
  with patch.object(server,'client',self.client()):r=await server.get_intra_hour_solar_forecasts('123',1)
  self.assertEqual(r['data']['rows'][0]['IntervalEnding'],'12/21/2026 23:55');self.assertEqual(r['data']['rows'][0]['Value'],'-12.340');self.assertEqual(r['data']['rows'][0]['Model'],'A');self.assertEqual(r['data']['rows'][0]['InUseFlag'],'N');self.assertIsNone(r['measurement_at']);self.assertIsNone(r['units']);self.assertEqual(len(r['sha256']),64);self.assertEqual(r['sha256'],r['data']['sha256']);self.assertEqual(r['published_at'],'2026-12-01T14:23:56-06:00')
 async def test_nonpublic_wrong_type_unlisted_and_nonascii_rejected_before_download(self):
  for kw,request in [({'security':'S'},'123'),({'report':'12301'},''),({'ident':'１２３'},''),({'extension':'xlsx'},''),({},'456')]:
   with patch.object(server,'client',self.client(**kw)):
    with self.assertRaises(ValueError):await server.get_intra_hour_solar_forecasts(request)
    self.assertEqual(len(self.calls),1)
 async def test_audience_classification_and_input_rejected_before_network(self):
  for field in ['audience','classification']:
   cat=[{'report_type_id':'21812','audience':'Public','classification':'Public'}];cat[0][field]='Restricted'
   with patch.object(server,'client',self.client()),patch.object(server,'CATALOG',cat):
    with self.assertRaises(ValueError):await server.get_intra_hour_solar_forecasts()
    self.assertEqual(self.calls,[])
  with patch.object(server,'client',self.client()):
   for doc,limit in [('https://example.org',1),('１２３',1),('',True),('',1.5),('',0),('',1001)]:
    with self.assertRaises(ValueError):await server.get_intra_hour_solar_forecasts(doc,limit)
   self.assertEqual(self.calls,[])
 async def test_wrong_variant_rejected_before_download_and_bad_csv_explicit(self):
  for name in ['INTRAHRSOLARFCASTNP4752_xml','INTRAHRSOLARFCASTNP4752_csv_extra','other']:
   with patch.object(server,'client',self.client(name=name)):
    with self.assertRaises(ValueError):await server.get_intra_hour_solar_forecasts()
    self.assertEqual(len(self.calls),1)
  with patch.object(server,'client',self.client(stream=Stream([b'wrong,header\n1,2']))):
   with self.assertRaisesRegex(ValueError,'schema'):await server.get_intra_hour_solar_forecasts()
 async def test_http_failure_no_substitution(self):
  with patch.object(server,'client',self.client(status=403)):
   with self.assertRaisesRegex(ValueError,'HTTP 403'):await server.get_intra_hour_solar_forecasts()
 async def test_byte_cap_checked_before_growth_and_exact_boundary(self):
  payload=book()
  for oversized in [False,True]:
   cap=4 if oversized else len(payload);stream=Stream([b'12',b'345',b'unread'] if oversized else [payload[:10],payload[10:]])
   client=self.client(stream=stream)
   with patch.object(server,'client',client):listing=await server.list_report_files(21812,100)
   MeasuredBuffer.peak=0
   with patch.object(server,'client',client),patch.object(server,'list_report_files',AsyncMock(return_value=listing)),patch.object(server,'MAX_FORECAST_DOWNLOAD',cap),patch.object(server,'bytearray',MeasuredBuffer,create=True):
    if oversized:
     with self.assertRaisesRegex(ValueError,'exceeds 2 MB'):await server.get_intra_hour_solar_forecasts()
    else:self.assertEqual((await server.get_intra_hour_solar_forecasts())['data']['total_rows'],1)
   self.assertLessEqual(MeasuredBuffer.peak,cap);self.assertEqual(stream.consumed,2);self.assertTrue(stream.closed)
