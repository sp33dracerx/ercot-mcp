import copy
import hashlib
import unittest
from storage_report import inspect_storage_pdf, MAX_DOWNLOAD


class StorageProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.content = b'%PDF-1.7\nopaque original bytes'
        self.doc = {'DocID':'123', 'SecurityStatus':'P', 'ReportTypeID':'23794',
                    'Extension':'pdf', 'PublishDate':'2026-12-23T08:49:27-06:00',
                    'FriendlyName':'Untrusted source text', 'ContentSize':'1'}
        self.catalog = [{'report_type_id':'23794','audience':'Public','classification':'Public'}]
        self.times = dict(listing_sha256='a'*64, listing_retrieved_at='2026-12-23T18:00:00+00:00',
                          fetch_started_at='2026-12-23T18:00:01+00:00', retrieved_at='2026-12-23T18:00:02+00:00')

    def call(self, **changes):
        return inspect_storage_pdf(changes.pop('content',self.content), changes.pop('document',self.doc),
                                   changes.pop('catalog',self.catalog), **(self.times | changes))

    def test_original_hash_and_no_numeric_inference(self):
        result=self.call(); self.assertEqual(result['sha256'],hashlib.sha256(self.content).hexdigest())
        self.assertEqual(result['bytes'],len(self.content));self.assertEqual(result['parse_status'],'unparsed')
        for key in ['report_date','measurement_at','units']: self.assertIsNone(result[key])
        self.assertEqual(result['published_at'],self.doc['PublishDate'])

    def test_both_catalog_gates(self):
        for key in ['audience','classification']:
            bad=copy.deepcopy(self.catalog);bad[0][key]='Private'
            with self.assertRaises(ValueError):self.call(catalog=bad)

    def test_document_gates(self):
        for key,value in [('SecurityStatus','R'),('ReportTypeID','1'),('Extension','zip')]:
            with self.assertRaises(ValueError):self.call(document=self.doc|{key:value})

    def test_ascii_id_and_fixed_url(self):
        for value in ['１２３','../secret','1&x=y',123,True,'', '1'*21]:
            with self.assertRaises(ValueError):self.call(document=self.doc|{'DocID':value})
        result=self.call(document=self.doc|{'download_url':'https://invalid.example/'})
        self.assertTrue(result['source_url'].endswith('doclookupId=123'))

    def test_actual_size_not_advisory(self):
        self.assertEqual(self.call()['bytes'],len(self.content))
        self.assertEqual(self.call(content=b'%PDF-1.7'+b'x'*(MAX_DOWNLOAD-8))['bytes'],MAX_DOWNLOAD)
        with self.assertRaises(ValueError):self.call(content=b'%PDF-1.7'+b'x'*(MAX_DOWNLOAD-7))
        for bad in [b'',b'<html>not pdf',bytearray(self.content)]:
            with self.assertRaises(ValueError):self.call(content=bad)

    def test_timestamp_order_and_timezone(self):
        for changes in [dict(retrieved_at='2026-12-23T17:00:00Z'),dict(fetch_started_at='2026-12-23'),dict(listing_retrieved_at=None)]:
            with self.assertRaises(ValueError):self.call(**changes)
        with self.assertRaises(ValueError):self.call(document=self.doc|{'PublishDate':'unknown'})

    def test_metadata_bounds_and_hash(self):
        for sha in ['', 'A'*64, 'a'*63, None]:
            with self.assertRaises(ValueError):self.call(listing_sha256=sha)
        for name in ['x'*513,{},True]:
            with self.assertRaises(ValueError):self.call(document=self.doc|{'FriendlyName':name})

    def test_input_is_not_modified_or_aliased(self):
        before=copy.deepcopy(self.doc);result=self.call();result['document']['FriendlyName']='changed'
        self.assertEqual(self.doc,before)
