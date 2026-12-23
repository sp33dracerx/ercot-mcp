"""Retained download-buffer limits with simulated decoded HTTP chunks."""
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import server
from price_report import COLUMNS


class Stream(httpx.AsyncByteStream):
    def __init__(self, chunks):
        self.chunks = chunks
        self.consumed = 0
        self.closed = False

    async def __aiter__(self):
        for chunk in self.chunks:
            self.consumed += 1
            yield chunk

    async def aclose(self):
        self.closed = True


class MeasuredBuffer(bytearray):
    peak = 0

    def extend(self, chunk):
        super().extend(chunk)
        type(self).peak = max(type(self).peak, len(self))


class BufferTests(unittest.IsolatedAsyncioTestCase):
    def client(self, stream):
        return server.ErcotClient(httpx.MockTransport(
            lambda request: httpx.Response(200, stream=stream)))

    async def test_json_buffer_rejects_before_growth_and_accepts_exact_cap(self):
        for oversized in (True, False):
            with self.subTest(oversized=oversized):
                stream = Stream([b'12', b'345', b'unread'] if oversized
                                else [b'{}', b'  '])
                client = self.client(stream)
                MeasuredBuffer.peak = 0
                with patch.object(server, 'MAX_BYTES', 4), patch.object(
                        server, 'bytearray', MeasuredBuffer, create=True):
                    if oversized:
                        with self.assertRaisesRegex(ValueError, 'exceeds 8 MB'):
                            await client.fetch('https://www.ercot.com/test')
                        self.assertEqual(client.cache, {})
                    else:
                        result = await client.fetch('https://www.ercot.com/test')
                        self.assertEqual(result['data'], {})
                        self.assertFalse(result['cached'])
                self.assertLessEqual(MeasuredBuffer.peak, 4)
                self.assertEqual(stream.consumed, 2)
                self.assertTrue(stream.closed)

    async def test_price_buffer_rejects_before_growth_and_accepts_exact_cap(self):
        payload = (','.join(COLUMNS) + '\n'
                   '12/16/2026,9,1,TEST_RN,RN,-1.13,N\n').encode()
        listing = {'source_url': 'https://www.ercot.com/catalog',
                   'retrieved_at_utc': '2026-12-16T00:00:00+00:00',
                   'cached': False, 'data': {'files': [{
                       'DocID': '123', 'ReportTypeID': '12301',
                       'FriendlyName': 'SPP_csv',
                       'PublishDate': '2026-12-16T00:00:00-06:00'}]}}
        for oversized in (True, False):
            with self.subTest(oversized=oversized):
                cap = 4 if oversized else len(payload)
                stream = Stream([b'12', b'345', b'unread'] if oversized
                                else [payload[:10], payload[10:]])
                MeasuredBuffer.peak = 0
                with patch.object(server, 'client', self.client(stream)), \
                     patch.object(server, 'MAX_DOWNLOAD', cap), \
                     patch.object(server, 'bytearray', MeasuredBuffer, create=True), \
                     patch.object(server, 'list_report_files', AsyncMock(return_value=listing)):
                    if oversized:
                        with self.assertRaisesRegex(ValueError, 'exceeds 2 MB'):
                            await server.get_settlement_point_prices('123', 5)
                    else:
                        result = await server.get_settlement_point_prices('123', 5)
                        self.assertEqual(result['data']['total_rows'], 1)
                        self.assertEqual(result['data']['rows'][0]['SettlementPointPrice'], '-1.13')
                self.assertLessEqual(MeasuredBuffer.peak, cap)
                self.assertEqual(stream.consumed, 2)
                self.assertTrue(stream.closed)


if __name__ == '__main__':
    unittest.main()
