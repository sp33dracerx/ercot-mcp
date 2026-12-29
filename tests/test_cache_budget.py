"""Cache admission and eviction must not alter source results or errors."""
import sys,unittest
from pathlib import Path
from unittest.mock import patch
import httpx
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server

class BudgetTests(unittest.IsolatedAsyncioTestCase):
    def client(self):
        self.requests=[]
        def respond(r):
            self.requests.append(str(r.url))
            if r.url.path=='/fail':return httpx.Response(503)
            return httpx.Response(200,json={'lastUpdated':'source-time','forecast':True,'value':'x'*1000})
        return server.ErcotClient(httpx.MockTransport(respond))

    async def test_budget_evicts_oldest_without_rewriting_results(self):
        c=self.client();a=await c.fetch('https://www.ercot.com/a')
        weight=server.cache_weight(a)
        with patch('server.CACHE_BUDGET_BYTES',weight*2-1):
            b=await c.fetch('https://www.ercot.com/b')
            self.assertEqual(a['data'],b['data'])
            self.assertLessEqual(c.cache_bytes,server.CACHE_BUDGET_BYTES)
            self.assertEqual(len(c.cache),1)
            self.assertTrue((await c.fetch('https://www.ercot.com/b'))['cached'])
            self.assertFalse((await c.fetch('https://www.ercot.com/a'))['cached'])

    async def test_single_oversized_response_bypasses_cache(self):
        c=self.client()
        with patch('server.CACHE_BUDGET_BYTES',1):
            for _ in range(2):
                r=await c.fetch('https://www.ercot.com/a')
                self.assertFalse(r['cached']);self.assertEqual(r['data']['lastUpdated'],'source-time')
            self.assertEqual(len(self.requests),2);self.assertFalse(c.cache);self.assertEqual(c.cache_bytes,0)

    async def test_exact_budget_and_expired_replacement(self):
        c=self.client();r=await c.fetch('https://www.ercot.com/a');weight=server.cache_weight(r)
        with patch('server.CACHE_BUDGET_BYTES',weight):
            key=next(iter(c.cache));stamp,payload=c.cache[key];c.cache[key]=(stamp-61,payload)
            fresh=await c.fetch('https://www.ercot.com/a')
            self.assertFalse(fresh['cached']);self.assertEqual(c.cache_bytes,weight)
            self.assertTrue((await c.fetch('https://www.ercot.com/a'))['cached'])

    async def test_failure_does_not_discard_valid_cached_entry(self):
        c=self.client();await c.fetch('https://www.ercot.com/a');before=c.cache_bytes
        with self.assertRaisesRegex(ValueError,'503'):await c.fetch('https://www.ercot.com/fail')
        self.assertEqual(c.cache_bytes,before);self.assertTrue((await c.fetch('https://www.ercot.com/a'))['cached'])

    async def test_entry_limit_and_accounting_after_repeated_eviction(self):
        c=self.client()
        for i in range(35):await c.fetch('https://www.ercot.com/'+str(i))
        self.assertEqual(len(c.cache),32)
        self.assertEqual(c.cache_bytes,sum(server.cache_weight(v[1]) for v in c.cache.values()))

    def test_nested_aliases_are_counted_once_per_entry(self):
        shared=['value'];a={'one':shared,'two':shared}
        b={'one':['value'],'two':['value']}
        self.assertLess(server.cache_weight(a),server.cache_weight(b))
