"""Source time and forecast provenance must survive caching unchanged."""
import sys
import unittest
from pathlib import Path
import httpx
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from server import ErcotClient

URL = 'https://www.ercot.com/api/1/services/read/dashboards/supply-demand.json'

class TimestampContractTests(unittest.IsolatedAsyncioTestCase):
    async def test_returned_payload_cannot_rewrite_cached_source_facts(self):
        original = {'lastUpdated': '2026-12-15 09:30:00-0600',
                    'series': [{'time': '2026-12-15 14:00:00-0600',
                                'forecast': True, 'value': -5}]}
        calls = []
        def respond(request):
            calls.append(request)
            return httpx.Response(200, json=original)
        c = ErcotClient(httpx.MockTransport(respond))
        first = await c.fetch(URL)
        self.assertEqual(first['data'], original)
        first['data']['lastUpdated'] = first['retrieved_at_utc']
        first['data']['series'][0]['forecast'] = False
        cached = await c.fetch(URL)
        self.assertEqual(cached['data'], original)
        cached['data']['series'][0]['value'] = 999
        self.assertEqual((await c.fetch(URL))['data'], original)
        self.assertEqual(len(calls), 1)
        self.assertTrue(cached['cached'])
        self.assertEqual(cached['retrieved_at_utc'], first['retrieved_at_utc'])

    async def test_missing_source_timestamp_not_inferred(self):
        original = {'series': [{'forecast': True, 'value': 2}]}
        c = ErcotClient(httpx.MockTransport(lambda r: httpx.Response(200, json=original)))
        for result in [await c.fetch(URL), await c.fetch(URL)]:
            self.assertEqual(result['data'], original)
            self.assertNotIn('lastUpdated', result['data'])
            self.assertIn('Fetch time does not establish freshness', result['measurement_time_note'])

    async def test_expired_source_failure_not_disguised_as_fresh_data(self):
        responses = iter([httpx.Response(200, json={'lastUpdated': 'old'}), httpx.Response(503)])
        c = ErcotClient(httpx.MockTransport(lambda r: next(responses)))
        await c.fetch(URL)
        # Expire only the cache entry; no wall-clock sleeps or fabricated dates.
        for key, (stamp, payload) in c.cache.copy().items():
            c.cache[key] = (stamp - 61, payload)
        with self.assertRaisesRegex(ValueError, '503'):
            await c.fetch(URL)
