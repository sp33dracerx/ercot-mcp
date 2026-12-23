"""Offline security/semantic fixtures; live evidence is a separate smoke check."""
import io
import sys
import unittest
import zipfile
from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import outage_report as outages
import server
from test_stream_buffer import Stream, MeasuredBuffer

HEADER = ','.join(outages.COLUMNS) + '\n'
ROW = '12/16/2026,01,-1.25,' + ','.join(['2'] * 11) + '\n'


def packed(text, name='outages.csv', extra=False, compression=zipfile.ZIP_DEFLATED):
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w', compression) as z:
        z.writestr(name, text)
        if extra:
            z.writestr('second.csv', text)
    return b.getvalue()


class ParserTests(unittest.TestCase):
    def test_plain_and_zip_preserve_signed_values_and_raw_hour(self):
        for blob in [(HEADER + ROW).encode(), packed(HEADER + ROW)]:
            result = outages.parse_outages(blob, 5)
            self.assertEqual(result['rows'][0]['TotalResourceMWZoneSouth'], '-1.25')
            self.assertEqual(result['rows'][0]['HourEnding'], '01')
            self.assertEqual(result['capacity_units'], 'MW')
            self.assertEqual(len(result['csv_sha256']), 64)

    def test_no_fixed_horizon_and_validate_tail_after_return_limit(self):
        result = outages.parse_outages(packed(HEADER + ROW * 192), 1)
        self.assertEqual((result['total_rows'], result['returned_rows'], result['truncated']), (192, 1, True))
        with self.assertRaises(ValueError):
            outages.parse_outages(packed(HEADER + ROW + 'bad,row\n'), 1)

    def test_schema_empty_date_hour_numeric_and_field_failures(self):
        for text in [HEADER, '<html>denied</html>', HEADER.replace('HourEnding', 'hour') + ROW,
                     HEADER + ROW.replace('12/16/2026', '99/99/2026'),
                     HEADER + ROW.replace(',01,', ',25,'), HEADER + ROW.replace(',01,', ',０１,'),
                     HEADER + ROW.replace('-1.25', 'NaN'), HEADER + ROW.replace('-1.25', 'Infinity'),
                     HEADER + ROW.replace('-1.25', ''), HEADER + ROW.replace('-1.25', '1' * 129)]:
            with self.subTest(text=text[:65]), self.assertRaises(ValueError):
                outages.parse_outages(text.encode(), 1)

    def test_archive_rejections(self):
        for blob in [packed(HEADER + ROW, '../outages.csv'), packed(HEADER + ROW, '/outages.csv'),
                     packed(HEADER + ROW, 'a\\b.csv'), packed(HEADER + ROW, 'C:a.csv'),
                     packed(HEADER + ROW, 'a.xml'), packed(HEADER + ROW, extra=True), b'PKbroken',
                     packed(HEADER + ROW, compression=zipfile.ZIP_BZIP2)]:
            with self.subTest(size=len(blob)), self.assertRaises(ValueError):
                outages.parse_outages(blob, 1)

    def test_caps_and_exact_download_boundary(self):
        data = packed(HEADER + ROW)
        with patch.object(outages, 'MAX_DOWNLOAD', len(data)):
            self.assertEqual(outages.parse_outages(data, 1)['total_rows'], 1)
        for field, cap, data in [('MAX_DOWNLOAD', 10, data), ('MAX_CSV', 10, data),
                                 ('MAX_ROWS', 1, packed(HEADER + ROW * 2))]:
            with patch.object(outages, field, cap), self.assertRaises(ValueError):
                outages.parse_outages(data, 1)
        for limit in [0, 1001, True, 1.5]:
            with self.assertRaises(ValueError):
                outages.parse_outages(data, limit)


class ToolTests(unittest.IsolatedAsyncioTestCase):
    def client(self, security='P', report='13103', ident='123', status=200, stream=None):
        self.calls = []
        def handler(request):
            self.calls.append(str(request.url))
            if request.url.path.endswith('IceDocListJsonWS'):
                return httpx.Response(200, json={'ListDocsByRptTypeRes': {'DocumentList': [{'Document': {
                    'SecurityStatus': security, 'DocID': ident, 'ReportTypeID': report,
                    'FriendlyName': 'HRLYRESOUTCAPNP3233_csv', 'Extension': 'zip',
                    'PublishDate': '2026-12-16T08:00:49-06:00'}}]}})
            if stream is not None:
                return httpx.Response(status, stream=stream)
            return httpx.Response(status, content=packed(HEADER + ROW))
        return server.ErcotClient(httpx.MockTransport(handler))

    async def test_public_provenance_and_interpretation(self):
        with patch.object(server, 'client', self.client()):
            result = await server.get_resource_outage_capacity('123', 1)
        self.assertEqual(result['data']['total_rows'], 1)
        self.assertEqual(result['published_at'], '2026-12-16T08:00:49-06:00')
        self.assertIsNone(result['measurement_at'])
        self.assertIn('not observed telemetry', result['interpretation'])
        self.assertEqual(len(result['sha256']), 64)

    async def test_security_type_and_unlisted_id_gates(self):
        for kwargs, requested in [({'security': 'S'}, '123'), ({'report': '12301'}, '123'),
                                  ({}, '456'), ({'ident': '１２３'}, '')]:
            with patch.object(server, 'client', self.client(**kwargs)):
                with self.assertRaises(ValueError):
                    await server.get_resource_outage_capacity(requested)
                self.assertEqual(len(self.calls), 1)

    async def test_audience_and_classification_before_network(self):
        for field in ['audience', 'classification']:
            catalog = [{'report_type_id': '13103', 'audience': 'Public', 'classification': 'Public'}]
            catalog[0][field] = 'Restricted'
            with patch.object(server, 'client', self.client()), patch.object(server, 'CATALOG', catalog):
                with self.assertRaises(ValueError):
                    await server.get_resource_outage_capacity()
                self.assertEqual(self.calls, [])

    async def test_invalid_input_and_upstream_failure(self):
        with patch.object(server, 'client', self.client()):
            for ident, limit in [('https://example.org', 1), ('１２３', 1), ('', 0)]:
                with self.assertRaises(ValueError):
                    await server.get_resource_outage_capacity(ident, limit)
            self.assertEqual(self.calls, [])
        with patch.object(server, 'client', self.client(status=403)):
            with self.assertRaisesRegex(ValueError, 'HTTP 403'):
                await server.get_resource_outage_capacity()

    async def test_stream_cap_before_growth_and_exact_cap(self):
        payload = (HEADER + ROW).encode()
        for oversized in (True, False):
            cap = 4 if oversized else len(payload)
            stream = Stream([b'12', b'345', b'unread'] if oversized else [payload[:10], payload[10:]])
            client = self.client(stream=stream)
            with patch.object(server, 'client', client):
                listing = await server.list_report_files(13103, 100)
            MeasuredBuffer.peak = 0
            with patch.object(server, 'client', client), \
                 patch.object(server, 'list_report_files', AsyncMock(return_value=listing)), \
                 patch.object(server, 'MAX_OUTAGE_DOWNLOAD', cap), \
                 patch.object(server, 'bytearray', MeasuredBuffer, create=True):
                if oversized:
                    with self.assertRaisesRegex(ValueError, 'exceeds 2 MB'):
                        await server.get_resource_outage_capacity()
                else:
                    result = await server.get_resource_outage_capacity()
                    self.assertEqual(result['data']['total_rows'], 1)
            self.assertLessEqual(MeasuredBuffer.peak, cap)
            self.assertEqual(stream.consumed, 2)
            self.assertTrue(stream.closed)


if __name__ == '__main__':
    unittest.main()
