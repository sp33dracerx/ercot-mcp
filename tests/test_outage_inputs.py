"""Outage input gates through direct and SDK calls; synthetic, no live reads."""
import unittest
from unittest.mock import AsyncMock, patch
import server


class OutageInputTests(unittest.IsolatedAsyncioTestCase):
    async def test_direct_nonstring_docids_rejected_before_listing(self):
        for value in [None, False, 0, 123, [], {}]:
            with self.subTest(value=value), patch.object(server, 'list_report_files', AsyncMock()) as listing:
                with self.assertRaisesRegex(ValueError, 'ASCII numeric'):
                    await server.get_resource_outage_capacity(doc_id=value)
                listing.assert_not_called()

    async def test_sdk_limits_are_not_coerced_before_function_gate(self):
        for value in [True, False, 1.0, 1.5, '5', None]:
            with self.subTest(value=value), patch.object(server, 'list_report_files', AsyncMock(side_effect=AssertionError('unexpected source access'))) as listing:
                with self.assertRaisesRegex(Exception, 'limit'):
                    await server.mcp.call_tool('get_resource_outage_capacity', {'limit': value})
                listing.assert_not_called()

    async def test_sdk_nonstring_docids_rejected_before_listing(self):
        for value in [None, False, 0, 123, [], {}]:
            with self.subTest(value=value), patch.object(server, 'list_report_files', AsyncMock(side_effect=AssertionError('unexpected source access'))) as listing:
                with self.assertRaisesRegex(Exception, 'doc_id'):
                    await server.mcp.call_tool('get_resource_outage_capacity', {'doc_id': value})
                listing.assert_not_called()

    async def test_valid_integer_and_string_reach_public_listing(self):
        with patch.object(server, 'list_report_files', AsyncMock(return_value={'data': {'files': []}})) as listing:
            with self.assertRaisesRegex(Exception, 'No matching recent public CSV'):
                await server.mcp.call_tool('get_resource_outage_capacity', {'limit': 1, 'doc_id': ''})
            listing.assert_awaited_once_with(13103, limit=100)


if __name__ == '__main__': unittest.main()
