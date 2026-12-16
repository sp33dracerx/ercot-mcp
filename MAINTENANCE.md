# Public catalog refresh: 2026-12-16

The current official website index now yields 423 public-audience records,
compared with 425 in the prior snapshot. NP6-651-M and NP6-652-M are absent
from the raw index; all 423 retained normalized records are otherwise unchanged.
The index contains 5,921 total records. Its original SHA-256 is
6532dfd86ec983a676ddb98a08126c66a3ec23a9300bdf74d134b599cf0e57ea,
fetched 2026-12-16T18:29:38.377907+00:00. This is retrieval time, not product
publication, measurement or an effective retirement date.

NP6-653-M remains Public in the current index. Earlier descriptions of both
legacy entries identify it as their successor. Live legacy detail URLs returned
HTTP200 generic pages without the expected EMIL content; this does not prove
cancellation or changed access. Cached search pages still show the prior
metadata. The refresh follows the current public index and makes no status
inference from absence. Historical snapshot content remains in Git history.

Public audience filtering is unchanged: 422 retained entries explicitly have
Public classification; the remaining entry lacks classification and remains
excluded from automatic report-file lookup. Both removed report types now fail
that gate. No private or authenticated report data were collected.

The 38 MCP tests and actual eleven-tool stdio smoke passed again after the
catalog change. A separate actual MCP catalog smoke confirmed 423 entries,
absent legacy searches, the retained successor and explicit rejection of both
removed report types. The first private catalog smoke omitted the SDK text-result
fallback for its final count check; corrected on the second attempt. This was
a verification-script failure, not a product failure. Existing live price/outage calls passed; their report
metadata remain unchanged. Queue's 24 tests and JavaScript checks passed;
November/October GIS snapshots are unchanged. No new tool or dependency.

The verification ledger accompanies the meaningful catalog update. Readme
counts are corrected, and pack coverage notes now reflect the existing public
outage reader and verified public price reader. Code licenses and ERCOT data
terms remain separate; third-party notices are unchanged.

Official primary sources:
- https://www.ercot.com/api/1/services/read/common/all-emil-items-search.json
- https://www.ercot.com/mp/data-products/data-product-details?id=np6-653-m
- https://www.ercot.com/mp/data-products/data-product-details?id=np6-651-m
- https://www.ercot.com/mp/data-products/data-product-details?id=np6-652-m

No new GitHub Actions execution is claimed. The previous manual MCP runtime
report and Queue runtime report are now stale; hourly scheduling remains
unverified. Queue heartbeat publication remains policy-blocked. The independent
cache-budget proposal remains open and unapproved.

Next: inspect the next official catalog revision and scheduled Actions event;
verify any new source change or runtime publication against its actual bytes.
Preserve source gates and do not treat absence as cancellation.

# Public outage-reader checkpoint: 2026-12-16

Added one bounded public capability, `get_resource_outage_capacity`, for report
NP3-233-CD / type 13103. Fresh public EMIL metadata and the official product page
identify Outage Scheduler data, including derates, rather than observed telemetry.
A gated live CSV ZIP, DocID 1311163949, published 2026-12-16T08:00:49-06:00,
contained 192 hourly rows and 14 columns with explicit MW names. Its raw date/hour
range ran from 12/15/2026 hour 24 to 12/23/2026 hour 23. The catalog's stated
168-hour lookahead therefore cannot serve as an exact row-count contract.

Acceptance: validate the full bounded file before returning a limited prefix,
preserve signed capacity/date/hour strings and hashes, reject nonpublic/unlisted
IDs and unsafe/oversized archives, and pass an actual MCP upstream call. A strict
report-specific schema was chosen over a generic parser so schema changes fail
explicitly. No new dependencies, authenticated calls or timestamp conversions.

All 38 MCP unit tests passed, including ten new offline outage methods. The first
buffer-fixture attempt also measured the separate JSON listing; it was corrected
to isolate the outage download before the successful second suite run. No product
failure was concealed. The actual eleven-tool stdio smoke passed. A separate live
MCP call validated all 192 rows and returned five from the same public DocID.
Original ZIP SHA-256: 73c68ebf01c889b47df526d506cad8475b463aef5b326fb3995e47b3e065448d.
Full retrieval times, catalog hash and decoded-CSV hash are in the domain status.
Mocks are offline security tests, not live integration evidence.

The earlier live price call validated 1,155 rows. Queue's 24 tests and JavaScript
checks passed; both refresh scripts found no substantive catalog/GIS change.
Timestamp-only verification-ledger output was retained privately. Monthly queue
history and definitions remain intact. No workflow-owned runtime file changed;
its last scheduled report is stale, so this engineering run does not establish
hourly runtime continuity. Queue heartbeat publication remains blocked by the
previously observed browser policy denial; no alternate write route was attempted.

Official sources and applicable access terms:
- https://www.ercot.com/mp/data-products/data-product-details?id=np3-233-cd
- https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId=13103
- https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId=1311163949
- https://www.ercot.com/about/governance/legal-notices/terms-of-use

ERCOT data remain subject to ERCOT terms, separate from the code license.
Authenticated API/token renewal, mobile/second-engine hosting QA and independent
review of the existing cache-budget proposal remain unresolved. Historical
identities and required license notices were not rewritten.

Next: verify a subsequent scheduled runtime publication against its actual run
and remote bytes; retain the outage horizon discrepancy until primary evidence
resolves it. Publish Queue's prepared heartbeat only through a verified permitted
write surface after recovering its current head and status SHA.

# Response-buffer checkpoint: 2026-12-16

The JSON and settlement-price downloaders appended each decoded HTTP chunk
before checking their existing 8 MB and 2 MB limits. An oversized chunk could
therefore grow the retained response buffer beyond its cap before rejection.
Both paths now check the prospective size before appending. Existing caps,
explicit errors, public catalog/document gates, source values and cache behavior
are preserved. No dependency or tool signature changed.

Two regression methods reproduced the failure: with a four-byte fixture cap,
both buffers retained five bytes before raising. After the fix they stay within
the cap, close rejected streams, stop before consuming further chunks and accept
valid responses exactly at the cap. Rejected JSON is not cached. The fixtures
simulate decoded chunks and measure retained bytearray length; they are not live
integration or process-memory measurements. A chunk already exists when the
application receives it. HTTP decoding, parser objects, cache copies and allocator
overhead remain outside this retained-buffer bound.

All 28 MCP unit tests and the actual ten-tool stdio initialize/discovery/status/
error smoke passed. A separate real MCP price call through the modified JSON
catalog and price download paths validated 1,155 rows and returned five from
DocID 1311152595, published 2026-12-16T07:17:01-06:00. Exact source hashes and
retrieval times are recorded in the domain checkpoint; publication/retrieval
times are not delivery times. All 24 Queue tests and JavaScript checks remained
passed. Both official refreshes found no substantive catalog/GIS change, and
monthly histories were retained. No new adapter was added.

This local ordering repair required repository evidence and failing resource
regressions; additional external research would not establish that invariant.
Live validation used official sources:

- https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId=12301
- https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId=1311152595

Applicable ERCOT data terms still govern upstream use; the code license grants
no additional data rights. Authenticated calls/token renewal remain unverified.
The separate cache-budget proposal still requires independent review and is not
part of this fix. Historical identities and license notices were not rewritten.

Next: inspect one recent public NP3-233-CD CSV using the existing public metadata
and document-security gates before proposing an outage reader. Current EMIL
metadata describes an Outage Scheduler lookahead for the next 168 hours, not
observed telemetry; actual file schema and units remain unverified.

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
