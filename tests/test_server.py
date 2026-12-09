import asyncio
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import httpx
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from server import ErcotClient, get_public_report

class Tests(unittest.IsolatedAsyncioTestCase):
    async def test_provenance_and_cache(self):
        calls = []
        def handle(request):
            calls.append(request)
            return httpx.Response(200, json={'lastUpdated': '2026-12-08T20:00:00', 'demand': 42000})
        c = ErcotClient(httpx.MockTransport(handle))
        a = await c.fetch('https://www.ercot.com/test')
        b = await c.fetch('https://www.ercot.com/test')
        self.assertFalse(a['cached']); self.assertTrue(b['cached'])
        self.assertEqual(len(calls), 1)
        self.assertEqual(a['retrieved_at_utc'], b['retrieved_at_utc'])
        self.assertEqual(a['data']['demand'], 42000)

    async def test_failed_requests_not_cached(self):
        for status in (401, 403, 429, 500):
            c = ErcotClient(httpx.MockTransport(lambda r: httpx.Response(status)))
            with self.assertRaisesRegex(ValueError, str(status)):
                await c.fetch('https://www.ercot.com/test')
            self.assertFalse(c.cache)

    async def test_invalid_json(self):
        c = ErcotClient(httpx.MockTransport(lambda r: httpx.Response(200, text='<html>')))
        with self.assertRaisesRegex(ValueError, 'invalid JSON'):
            await c.fetch('https://www.ercot.com/test')

    async def test_missing_credentials(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, 'Set ERCOT'):
                await ErcotClient().fetch('https://api.ercot.com', authenticated=True)

    async def test_auth_headers(self):
        def handle(r):
            self.assertEqual(r.headers['Authorization'], 'Bearer test-token')
            self.assertEqual(r.headers['Ocp-Apim-Subscription-Key'], 'test-key')
            return httpx.Response(200, json={})
        with patch.dict(os.environ, {'ERCOT_SUBSCRIPTION_KEY': 'test-key', 'ERCOT_ID_TOKEN': 'test-token'}):
            await ErcotClient(httpx.MockTransport(handle)).fetch('https://api.ercot.com', authenticated=True)

    async def test_blocks_arbitrary_urls_and_traversal(self):
        for p in ['https://evil.example', '../secret', 'x/%2e%2e', 'x?a=1', 'x/y/z']:
            with self.assertRaises(ValueError):
                await get_public_report(p)
        with self.assertRaises(ValueError):
            await get_public_report('product', size=1001)

    async def test_response_bound(self):
        with patch('server.MAX_BYTES', 10):
            c = ErcotClient(httpx.MockTransport(lambda r: httpx.Response(200, content=b'x'*11)))
            with self.assertRaisesRegex(ValueError, 'exceeds'):
                await c.fetch('https://www.ercot.com/test')

if __name__ == '__main__':
    unittest.main()
