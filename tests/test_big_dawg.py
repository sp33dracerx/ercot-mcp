import json,sys,unittest
from pathlib import Path
from unittest.mock import patch
import httpx
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
from big_dawg_pack.refresh_catalog import normalize
class PackTests(unittest.IsolatedAsyncioTestCase):
 def test_only_public_metadata_retained(self):
  def record(a):return {'audience_o':{'item':{'key':a}},'emilId_s':a}
  self.assertEqual([r['id'] for r in normalize([record('Public'),record('QSE')])],['Public'])
  with self.assertRaises(ValueError):normalize([record('QSE')])
 def test_search_and_pagination(self):
  r=server.search_data_catalog('settlement point',limit=2)
  self.assertGreater(r['total'],2);self.assertEqual(len(r['results']),2)
  with self.assertRaises(ValueError):server.search_data_catalog(limit=101)
 async def test_unknown_feed_and_restricted_report(self):
  with self.assertRaises(ValueError):await server.get_dashboard('https://evil.example')
  with self.assertRaises(ValueError):await server.list_report_files(999999999)
 async def test_public_file_filter_and_url(self):
  def handle(r):return httpx.Response(200,json={'ListDocsByRptTypeRes':{'DocumentList':[
   {'Document':{'DocID':'123','ReportTypeID':'15933','SecurityStatus':'P','PublishDate':'2026-12-01'}},
   {'Document':{'DocID':'456','SecurityStatus':'S'}},
   {'Document':{'DocID':'../evil','SecurityStatus':'P'}}]}})
  with patch.object(server,'client',server.ErcotClient(httpx.MockTransport(handle))):
   r=await server.list_report_files(15933)
   self.assertEqual(r['data']['total_public_files'],1)
   self.assertTrue(r['data']['files'][0]['download_url'].endswith('=123'))
 def test_failed_feed_not_exposed(self):
  self.assertNotIn('lmpContourMap',server.DASHBOARDS)
  self.assertEqual(len(server.DASHBOARDS),11)
if __name__=='__main__':unittest.main()
