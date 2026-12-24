"""Mocked transport rejection cases; not live integration validation."""
import hashlib
import json
import unittest
from unittest.mock import patch
import httpx
import server
import storage_adapter as adapter
from test_stream_buffer import Stream, MeasuredBuffer

PDF = b'%PDF-1.7\nopaque source bytes'
CAT = [{'report_type_id':'23794','audience':'Public','classification':'Public'}]


def document(**changes):
    return dict(DocID='123',SecurityStatus='P',ReportTypeID='23794',Extension='pdf',
                PublishDate='2026-12-23T08:49:27-06:00',FriendlyName='Daily report',ContentSize='1') | changes


class StorageAdapterTests(unittest.IsolatedAsyncioTestCase):
    def setup_transport(self, docs=None, status=200, pdf=PDF, listing_stream=None, pdf_stream=None):
        self.calls=[]
        self.listing=json.dumps({'ListDocsByRptTypeRes':{'DocumentList':[
            {'Document':d} for d in (docs if docs is not None else [document()])]}}).encode()
        def handler(request):
            self.calls.append(str(request.url))
            if request.url.path.endswith('IceDocListJsonWS'):
                return httpx.Response(200,stream=listing_stream) if listing_stream is not None else httpx.Response(200,content=self.listing)
            return httpx.Response(status,stream=pdf_stream) if pdf_stream is not None else httpx.Response(status,content=pdf)
        return httpx.MockTransport(handler)

    async def test_hashes_times_and_unparsed_status(self):
        transport=self.setup_transport()
        with patch.object(server,'client',server.ErcotClient(transport)),patch.object(server,'CATALOG',CAT):
            result=await server.get_storage_report_provenance('123')
        self.assertEqual(result['sha256'],hashlib.sha256(PDF).hexdigest())
        self.assertEqual(result['catalog_sha256'],hashlib.sha256(self.listing).hexdigest())
        self.assertEqual(result['published_at'],'2026-12-23T08:49:27-06:00')
        self.assertEqual(result['parse_status'],'unparsed');self.assertIsNone(result['report_date'])
        self.assertIsNone(result['measurement_at']);self.assertEqual(len(self.calls),2)

    async def test_input_and_catalog_gates_before_network(self):
        transport=self.setup_transport()
        for doc in ['../secret','１２３',True,12,'1'*21]:
            with self.assertRaises(ValueError):await adapter.get_storage_report(doc,CAT,transport)
        for field in ['audience','classification']:
            with self.assertRaises(ValueError):await adapter.get_storage_report('',[CAT[0]|{field:'Restricted'}],transport)
        self.assertEqual(self.calls,[])

    async def test_document_gates_and_unlisted_id(self):
        for d,requested in [(document(SecurityStatus='R'),''),(document(ReportTypeID='1'),''),
                            (document(Extension='zip'),''),(document(DocID='１２３'),''),(document(),'999')]:
            transport=self.setup_transport([d])
            with self.assertRaises(ValueError):await adapter.get_storage_report(requested,CAT,transport)
            self.assertEqual(len(self.calls),1)

    async def test_order_by_publication_instant(self):
        docs=[document(DocID='1',PublishDate='2026-12-23T10:00:00+00:00'),
              document(DocID='2',PublishDate='2026-12-23T08:00:00-06:00')]
        result=await adapter.get_storage_report('',CAT,self.setup_transport(docs))
        self.assertEqual(result['document']['DocID'],'2')

    async def test_recent_bound_and_duplicates(self):
        docs=[document(DocID=str(i),PublishDate=f'2026-12-23T10:{i//60:02}:{i%60:02}+00:00') for i in range(101)]
        with self.assertRaises(ValueError):await adapter.get_storage_report('0',CAT,self.setup_transport(docs))
        self.assertEqual(len(self.calls),1)
        with self.assertRaises(ValueError):await adapter.get_storage_report('',CAT,self.setup_transport([document(),document()]))
        self.assertEqual(len(self.calls),1)

    async def test_invalid_dates_and_pdf(self):
        for date in ['2026-12-23','unknown',None]:
            with self.assertRaises(ValueError):await adapter.get_storage_report('',CAT,self.setup_transport([document(PublishDate=date)]))
            self.assertEqual(len(self.calls),1)
        with self.assertRaises(ValueError):await adapter.get_storage_report('',CAT,self.setup_transport(pdf=b'<html>error'))

    async def test_redirect_and_http_failure_no_substitution(self):
        for status in [302,403,500]:
            with self.assertRaisesRegex(ValueError,'HTTP '+str(status)):
                await adapter.get_storage_report('',CAT,self.setup_transport(status=status))
            self.assertEqual(len(self.calls),2)

    async def test_listing_and_pdf_caps_before_growth(self):
        for kind in ['listing','pdf']:
            stream=Stream([b'12',b'345',b'unread']);kwargs={kind+'_stream':stream}
            transport=self.setup_transport(**kwargs);buffers=[]
            class TrackedBuffer(bytearray):
                def __init__(self):
                    super().__init__();self.peak=0;buffers.append(self)
                def extend(self, chunk):
                    super().extend(chunk);self.peak=max(self.peak,len(self))
            cap='MAX_LISTING' if kind=='listing' else 'MAX_DOWNLOAD'
            with patch.object(adapter,cap,4),patch.object(adapter,'bytearray',TrackedBuffer,create=True):
                with self.assertRaisesRegex(ValueError,'byte limit'):await adapter.get_storage_report('',CAT,transport)
            self.assertLessEqual(buffers[-1].peak,4);self.assertEqual(stream.consumed,2);self.assertTrue(stream.closed)

    async def test_exact_pdf_cap(self):
        with patch.object(adapter,'MAX_DOWNLOAD',len(PDF)):
            result=await adapter.get_storage_report('',CAT,self.setup_transport())
        self.assertEqual(result['bytes'],len(PDF))
