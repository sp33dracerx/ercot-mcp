# Maintenance checkpoint: 2026-12-11

## Scope and acceptance

Start from current GitHub heads and repository instructions. Prioritize demonstrated failures and fresh data, then add at most one bounded capability. Acceptance for this run: read a real public NP6-905-CD price file through MCP, preserve source strings including signed prices and delivery/DST fields, retain publication time and raw-file provenance, reject unsafe/oversized/schema-invalid inputs and pass the existing suites. Do not claim coverage of every ERCOT report.

## Verified state

Base heads: MCP `3e0c3d3aa016d1513c3e7040bcb2b473f4fe96a2`; Queue Explorer `9c770d2d0e0a1ca587942160a170f25f3d6936e5`. No open issues were returned by either repository issue search at this checkpoint.

Both refresh scripts completed against official ERCOT sources. The EMIL index hash and 425 retained public-audience records were unchanged; 11 allowlisted dashboards returned JSON. The excluded locational-map path still returned HTTP 404. Feed JSON byte counts vary as measurements update and do not establish measurement freshness. Routine check-time/size changes were not committed over the existing dashboard ledger. Public GIS inputs remain November 2026 (1,745 Large Gen records; 449,262.12 signed MW) and October 2026; Queue Explorer reported no substantive snapshot change. Prior monthly histories remain intact.

Added `get_settlement_point_prices`: a public-classified catalog gate and public document-security gate precede a download from the fixed ERCOT host. It selects the latest CSV among 100 newest public entries, or a matching recent DocID. Exact-schema CSV and a single CSV member in ZIP are supported, with download/decompression/row/field limits; arbitrary URLs, extra members, traversal paths, nonfinite prices and malformed records fail explicitly. Source values remain strings. No UTC delivery time, price unit conversion, trading action or dispatch decision is inferred.

The live stdio MCP call on 2026-12-11 at 14:28 UTC retrieved document 1309217660, published at 08:17:02 -06:00. It validated all 1,155 rows and returned five. Download SHA-256: `af9df82bcabe2f82342b1abadabc84e77473c07df24f234b9461452ca92263f4`. Full provenance and archive member are in `big_dawg_pack/settlement_price_verification.json`. Publication/fetch time is not delivery time. This is live evidence for one file, not a guarantee of future format compatibility.

## Checks and dependency graph

Public EMIL classification -> public file listing -> bounded download -> strict parser -> MCP provenance -> consumer. No new dependency was added; ZIP/CSV parsing uses the Python standard library. Keep `price_report.py` adjacent to `server.py` when installing.

- MCP: 23 unit tests passed, including negative prices, truncation with full-input validation, ZIP boundaries, size/row limits, schema errors, public-security gates and download failures. Mocked HTTP tests are offline evidence only.
- Actual offline stdio MCP initialize/discovery/status/invalid-input checks passed with 10 tools.
- Separate real stdio upstream price smoke passed; see the verification record.
- Queue Explorer: all 12 unit tests and `node --check app.js` passed. Regression coverage includes unique identifiers, signed quantities, placeholder dates, milestone distinctions, revision selection, retained history and no-change writes.
- `git diff --check` passed. No timestamp-only data refresh committed.

## Sources and access

- Product: https://www.ercot.com/mp/data-products/data-product-details?id=NP6-905-CD (public audience/classification; published formats ZIP/CSV/XML).
- Public listing: https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId=12301
- Download: https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId=1309217660
- GIS: https://www.ercot.com/mp/data-products/data-product-details?id=PG7-200-ER
- EMIL: https://www.ercot.com/api/1/services/read/common/all-emil-items-search.json

ERCOT remains the data publisher; repository code licensing does not grant rights to upstream data. Follow ERCOT terms and report specifications. No restricted data, new account or paid access was used. Existing third-party legal attribution is preserved.

## Lessons, limitations and exact next task

The MCP SDK's minimal child environment omits configured proxy variables. The optional live harness now preserves network/proxy/certificate settings without logging values. Bare-dict tool responses can arrive as JSON text rather than structuredContent; the harness handles both. Initial harness failures were corrected before claiming live success.

Authenticated report calls/token renewal, Queue Explorer hosting/browser QA, other generic CSV/ZIP/XLSX parsers and external regulatory/plant/weather connectors remain unverified or unimplemented. Missing queue records are not cancellation evidence; synchronization approval is not commercial operation. Forecasts remain forecasts.

Connector writes still return 403 and CLI authentication is unavailable. The existing signed-in GitHub browser upload is the publication fallback; verify resulting remote files and commit heads before reporting shipment. Historical commit identities/content are unchanged; no history rewrite or account identity change was performed.

Next: fetch fresh heads, run both refreshes, compare source content without timestamp churn, rerun protocol and bounded live price checks. If new GIS data arrives, retain prior workbook snapshots and reconcile the stated populations. Investigate authenticated API readiness only when authorized credentials are present; otherwise assess one independently justified public report format against real upstream bytes and boundary tests. Never restore removed personal references.
