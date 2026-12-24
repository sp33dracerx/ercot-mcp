"""Public discovery gates using synthetic transports; not live validation."""
import unittest
from unittest.mock import patch
import httpx
import server

CAT=[{'report_type_id':'15933','audience':'Public','classification':'Public'}]


class PublicListingTests(unittest.IsolatedAsyncioTestCase):
    def client(self, documents):
        self.calls=[]
        def handler(request):
            self.calls.append(str(request.url))
            return httpx.Response(200,json={'ListDocsByRptTypeRes':{'DocumentList':documents}})
        return server.ErcotClient(httpx.MockTransport(handler))

    async def test_both_catalog_gates_before_fetch(self):
        for field in ['audience','classification']:
            with patch.object(server,'CATALOG',[CAT[0]|{field:'Restricted'}]),patch.object(server,'client',self.client([])):
                with self.assertRaises(ValueError):await server.list_report_files(15933)
                self.assertEqual(self.calls,[])

    async def test_ascii_identifier_matching_report_and_public_document(self):
        valid={'DocID':'123','ReportTypeID':'15933','SecurityStatus':'P','PublishDate':'2026-12-01'}
        docs=[{'Document':valid}]+[{'Document':valid|change} for change in [
            {'DocID':'１２３'},{'DocID':'1'*21},{'ReportTypeID':'999'},
            {'ReportTypeID':None},{'SecurityStatus':'S'},{'DocID':'../secret'}]]
        with patch.object(server,'CATALOG',CAT),patch.object(server,'client',self.client(docs)):
            result=await server.list_report_files(15933)
        self.assertEqual(result['data']['total_public_files'],1)
        self.assertTrue(result['data']['files'][0]['download_url'].endswith('=123'))

    async def test_strict_numeric_inputs_before_fetch(self):
        with patch.object(server,'CATALOG',CAT),patch.object(server,'client',self.client([])):
            for report,limit in [(True,1),(15933.0,1),('15933',1),(15933,True),(15933,1.5),(15933,0),(15933,101)]:
                with self.assertRaises(ValueError):await server.list_report_files(report,limit)
            self.assertEqual(self.calls,[])

    async def test_malformed_population_explicit_error(self):
        for population in ['not a list',{'Document':{}},123]:
            with patch.object(server,'CATALOG',CAT),patch.object(server,'client',self.client(population)):
                with self.assertRaisesRegex(ValueError,'schema'):await server.list_report_files(15933)

    async def test_malformed_members_filtered_without_fabrication(self):
        valid={'DocID':'123','ReportTypeID':'15933','SecurityStatus':'P','PublishDate':'2026-12-01'}
        docs=[None,[],{'Document':None},{'Document':valid|{'PublishDate':{}}},{'Document':valid}]
        with patch.object(server,'CATALOG',CAT),patch.object(server,'client',self.client(docs)):
            result=await server.list_report_files(15933)
        self.assertEqual(result['data']['files'][0]['PublishDate'],'2026-12-01')
        self.assertEqual(result['data']['total_public_files'],1)
