"""Synthetic MCP-result checks for diagnostics; no live upstream validation."""
import importlib.util
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from mcp.types import CallToolResult, TextContent

spec = importlib.util.spec_from_file_location('outage_smoke', Path(__file__).with_name('live_outage_smoke.py'))
smoke = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smoke)


class Context:
    def __init__(self, value): self.value = value
    async def __aenter__(self): return self.value
    async def __aexit__(self, *args): return False


class Session(Context):
    def __init__(self, result):
        super().__init__(self)
        self.result = result
        self.calls = []
    async def initialize(self): pass
    async def call_tool(self, name, arguments):
        self.calls.append((name, arguments))
        return self.result


class OutageSmokeTests(unittest.IsolatedAsyncioTestCase):
    async def run_result(self, result, evidence):
        session = Session(result)
        with patch.object(smoke, 'stdio_client', return_value=Context((None, None))), \
             patch.object(smoke, 'ClientSession', return_value=session):
            try:
                with redirect_stdout(io.StringIO()):
                    await smoke.main(evidence)
            finally:
                self.assertEqual(session.calls, [('get_resource_outage_capacity', {'limit': 5})])

    async def test_error_preserves_bounded_detail_and_replaces_stale_success(self):
        result = CallToolResult(isError=True, content=[TextContent(type='text', text='HTTP 502\nsource unavailable\x1b ' + 'x' * 10000)])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'evidence.json'
            path.write_text('{"status":"passed","old_source":true}')
            with self.assertRaisesRegex(RuntimeError, 'HTTP 502'):
                await self.run_result(result, path)
            evidence = json.loads(path.read_text())
            self.assertEqual(evidence['status'], 'error')
            self.assertEqual(evidence['tool'], 'get_resource_outage_capacity')
            self.assertLessEqual(len(evidence['error_detail']), 512)
            self.assertNotIn('\x1b', evidence['error_detail'])
            self.assertNotIn('\n', evidence['error_detail'])
            self.assertTrue(evidence['error_text_truncated'])
            self.assertNotIn('old_source', evidence)
            self.assertNotIn('data', evidence)

    async def test_error_without_text_has_explicit_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'evidence.json'
            with self.assertRaisesRegex(RuntimeError, 'without text'):
                await self.run_result(CallToolResult(isError=True, content=[]), path)
            evidence = json.loads(path.read_text())
            self.assertEqual(evidence['status'], 'error')
            self.assertFalse(evidence['error_text_truncated'])

    async def test_success_keeps_source_provenance_and_summary(self):
        data = {'source_url': 'https://www.ercot.com/example', 'published_at': '2026-12-23T22:00:51-06:00',
                'sha256': 'a' * 64, 'document': {'DocID': '123'},
                'data': {'returned_rows': 5, 'total_rows': 192, 'rows': [{'MW': '-1'}] * 5}}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'evidence.json'
            await self.run_result(CallToolResult(isError=False, content=[], structuredContent=data), path)
            evidence = json.loads(path.read_text())
            self.assertEqual(evidence['sha256'], data['sha256'])
            self.assertEqual(evidence['published_at'], data['published_at'])
            self.assertEqual(evidence['parsed'], {'returned_rows': 5, 'total_rows': 192})


if __name__ == '__main__': unittest.main()
