"""Offline public-gate and bounded-download tests; not live integration."""
import unittest
from unittest.mock import patch,AsyncMock
import httpx
import server
from test_cost_rows import book
from test_stream_buffer import Stream,MeasuredBuffer
class CostToolTests(unittest.IsolatedAsyncioTestCase):
 def client(self,security='P',report='27292',ident='123',name='GIS_Trans_Interconnection_Cost_November2026',extension='xlsx',status=200,stream=None):
  self.calls=[]
  def handle(request):
   self.calls.append(str(request.url))
   if request.url.path.endswith('IceDocListJsonWS'):return httpx.Response(200,json={'ListDocsByRptTypeRes':{'DocumentList':[{'Document':{'SecurityStatus':security,'DocID':ident,'ReportTypeID':report,'FriendlyName':name,'Extension':extension,'PublishDate':'2026-12-01T14:23:56-06:00'}}]}})
   return httpx.Response(status,stream=stream) if stream is not None else httpx.Response(status,content=book())
  return server.ErcotClient(httpx.MockTransport(handle))
 async def test_exact_provenance_and_report_month_separate_from_approval(self):
  with patch.object(server,'client',self.client()):r=await server.get_transmission_interconnection_costs('123',1)
  self.assertEqual(r['reporting_month'],'2026-11');self.assertEqual(r['data']['rows'][0]['approved_for_energization']['date'],'2011-07-05');self.assertEqual(r['data']['rows'][0]['costs']['G'],'-0.000000000000000000001');self.assertIsNone(r['measurement_at']);self.assertIsNone(r['currency']);self.assertEqual(len(r['sha256']),64);self.assertEqual(r['published_at'],'2026-12-01T14:23:56-06:00')
 async def test_nonpublic_wrong_type_unlisted_and_nonascii_rejected_before_download(self):
  for kw,request in [({'security':'S'},'123'),({'report':'12301'},''),({'ident':'１２３'},''),({'extension':'zip'},''),({},'456')]:
   with patch.object(server,'client',self.client(**kw)):
    with self.assertRaises(ValueError):await server.get_transmission_interconnection_costs(request)
    self.assertEqual(len(self.calls),1)
 async def test_audience_classification_and_input_rejected_before_network(self):
  for field in ['audience','classification']:
   cat=[{'report_type_id':'27292','audience':'Public','classification':'Public'}];cat[0][field]='Restricted'
   with patch.object(server,'client',self.client()),patch.object(server,'CATALOG',cat):
    with self.assertRaises(ValueError):await server.get_transmission_interconnection_costs()
    self.assertEqual(self.calls,[])
  with patch.object(server,'client',self.client()):
   for doc,limit in [('https://example.org',1),('１２３',1),('',True),('',1.5),('',0),('',1001)]:
    with self.assertRaises(ValueError):await server.get_transmission_interconnection_costs(doc,limit)
   self.assertEqual(self.calls,[])
 async def test_month_schema_rejection_without_inference(self):
  for name in ['GIS_Trans_Interconnection_Cost_Foo2026','GIS_Trans_Interconnection_Cost_November0000','GIS_Trans_Interconnection_Cost_November2026_extra','November2026']:
   with patch.object(server,'client',self.client(name=name)):
    with self.assertRaises(ValueError):await server.get_transmission_interconnection_costs()
    self.assertEqual(len(self.calls),1)
 async def test_http_failure_no_substitution(self):
  with patch.object(server,'client',self.client(status=403)):
   with self.assertRaisesRegex(ValueError,'HTTP 403'):await server.get_transmission_interconnection_costs()
 async def test_byte_cap_checked_before_growth_and_exact_boundary(self):
  payload=book()
  for oversized in [False,True]:
   cap=4 if oversized else len(payload);stream=Stream([b'12',b'345',b'unread'] if oversized else [payload[:10],payload[10:]])
   client=self.client(stream=stream)
   with patch.object(server,'client',client):listing=await server.list_report_files(27292,100)
   MeasuredBuffer.peak=0
   with patch.object(server,'client',client),patch.object(server,'list_report_files',AsyncMock(return_value=listing)),patch.object(server,'MAX_COST_DOWNLOAD',cap),patch.object(server,'bytearray',MeasuredBuffer,create=True):
    if oversized:
     with self.assertRaisesRegex(ValueError,'exceeds 2 MB'):await server.get_transmission_interconnection_costs()
    else:self.assertEqual((await server.get_transmission_interconnection_costs())['data']['total_rows'],1)
   self.assertLessEqual(MeasuredBuffer.peak,cap);self.assertEqual(stream.consumed,2);self.assertTrue(stream.closed)
