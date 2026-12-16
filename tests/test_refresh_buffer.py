"""Offline retained-buffer regressions for the public catalog refresher."""
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch
import httpx

spec = importlib.util.spec_from_file_location('refresh_catalog_buffer_test',
    Path(__file__).resolve().parents[1] / 'big_dawg_pack' / 'refresh_catalog.py')
refresh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(refresh)

class Stream(httpx.SyncByteStream):
    def __init__(self, chunks):
        self.chunks = chunks
        self.consumed = 0
        self.closed = False
    def __iter__(self):
        for chunk in self.chunks:
            self.consumed += 1
            yield chunk
    def close(self):
        self.closed = True

class MeasuredBuffer(bytearray):
    peak = 0
    def extend(self, chunk):
        super().extend(chunk)
        type(self).peak = max(type(self).peak, len(self))

class RefreshBufferTests(unittest.TestCase):
    def fetch(self, stream, cap):
        with httpx.Client(transport=httpx.MockTransport(
                lambda request: httpx.Response(200, stream=stream))) as client:
            return refresh.bounded_get(client, 'https://www.ercot.com/test', cap)

    def test_reject_before_buffer_growth_and_stop_tail(self):
        for chunks in [[b'12', b'345', b'unread'], [b'12345', b'unread']]:
            with self.subTest(chunks=chunks):
                stream = Stream(chunks)
                MeasuredBuffer.peak = 0
                with patch.object(refresh, 'bytearray', MeasuredBuffer, create=True):
                    with self.assertRaisesRegex(ValueError, 'Response exceeds configured size cap'):
                        self.fetch(stream, 4)
                self.assertLessEqual(MeasuredBuffer.peak, 4)
                self.assertEqual(stream.consumed, len(chunks)-1)
                self.assertTrue(stream.closed)

    def test_exact_boundary_returns_original_bytes_and_closes(self):
        stream = Stream([b'12', b'34'])
        MeasuredBuffer.peak = 0
        with patch.object(refresh, 'bytearray', MeasuredBuffer, create=True):
            self.assertEqual(self.fetch(stream, 4), b'1234')
        self.assertEqual(MeasuredBuffer.peak, 4)
        self.assertEqual(stream.consumed, 2)
        self.assertTrue(stream.closed)

if __name__ == '__main__':
    unittest.main()
