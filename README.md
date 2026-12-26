# SP33D ERCOT MCP

Connect an MCP-compatible AI assistant to ERCOT supply/demand, generation fuel mix, and the authenticated public-report catalog. An independent open-source project. Not affiliated with or endorsed by ERCOT.

Licensed under the MIT License. See [LICENSE](LICENSE). The license covers this project's code, not ERCOT data or third-party dependencies. ERCOT data access and use remain subject to ERCOT terms.

## BIG DAWG PACK

[Explore the pack](big_dawg_pack/README.md): 423 public-audience ERCOT product metadata entries, eleven verified dashboard feeds, searchable catalog tools, public report-file discovery, source checks and a broader OSINT research map. This is expanded documented coverage, not a claim to possess every ERCOT dataset.

New tools: `search_data_catalog`, `list_dashboard_feeds`, `get_dashboard`, `list_report_files`. Keep the `big_dawg_pack` folder beside `server.py` when installing.

## Public settlement-price file reader

`get_settlement_point_prices(doc_id="", limit=100)` reads the latest public CSV variant of report NP6-905-CD (type 12301). It checks the public catalog first, downloads only a listed DocID, then validates plain UTF-8 CSV or a ZIP containing one CSV. An explicit ID must appear among the 100 newest public entries. Limits require strict integers from 1 to 1,000; DocIDs require an empty string or ASCII numeric string. Invalid types are rejected before listing or download access. No API credentials are needed.

The response includes source/catalog URLs, retrieval and publication times, SHA-256, archive member, total/returned row counts and a truncation flag. All delivery fields, point metadata and price strings are preserved, including negative prices. DeliveryHour, DeliveryInterval and DSTFlag remain source values; they are not inferred UTC times. Consult ERCOT's specification for price units. No trading, dispatch or monetary calculations are performed.

Limits: 2 MB downloaded, 8 MB decompressed, one non-encrypted stored/deflated CSV member, 50,000 validated rows, at most 1,000 returned rows, exact seven-column schema and bounded fields. Unsafe member paths, arbitrary URLs, nonpublic/unlisted IDs, unsupported formats, malformed rows and schema drift fail explicitly. It is not a general ZIP/XLSX/XML parser. Keep `price_report.py` beside `server.py` when installing.

## Public resource-outage capacity reader

`get_resource_outage_capacity(doc_id="", limit=100)` reads NP3-233-CD (type 13103) without API credentials. It requires Public audience and classification, then a Public-security document in the recent catalog. It selects the latest CSV variant among 100 public entries, or an explicit listed numeric DocID; arbitrary URLs are rejected.

The exact 14-column CSV schema identifies capacity in MW by load zone and resource category. Values, signs, Date and HourEnding remain source strings. ERCOT describes Outage Scheduler records including derates, rather than observed telemetry. Resource columns exclude IRR and new equipment, which have separate columns; consult the [official product description](https://www.ercot.com/mp/data-products/data-product-details?id=np3-233-cd) for all exclusions. No operation approval, realized outcome, UTC conversion or category sum is inferred.

A live file on 2026-12-16 contained 192 rows, including past and future hours, despite the catalog description's 168-hour lookahead. The reader validates all rows and reports the actual count; it does not enforce 168 rows. Source/catalog URLs, publication/fetch times, original-file and decoded-CSV SHA-256, archive member and truncation are returned. Measurement time remains unknown.

Limits: 2 MB downloaded, 8 MB CSV, one safe non-encrypted stored/deflated ZIP member, 50,000 validated rows, 128-character fields and at most 1,000 returned rows. Plain UTF-8 CSV is also accepted. Schema drift, malformed dates/hours, nonfinite capacities, oversized files and unsupported archives fail explicitly. These limits constrain retained data, not total process memory. Keep `outage_report.py` beside `server.py`; no new dependency is needed. ERCOT attribution and data terms apply; the project's MIT license covers code, not upstream data.

## Public transmission interconnection costs

`get_transmission_interconnection_costs(doc_id="", limit=100)` reads report type 27292 public XLSX files through the observed bounded row decoder. It requires Public audience/classification and a public-security document among the latest 100 listed files. Defaults to the newest XLSX; explicit IDs must be listed ASCII digits. Downloads reject redirects and stop before exceeding 2 MB.

The report month comes strictly from the catalog FriendlyName, independently of approval dates. Exact cost lexemes, missing/zero/signed values, original cells, workbook date system, document metadata, source URLs, hashes and fetch/publication times are retained. All rows are validated before truncation. Missing and 1900 placeholder dates remain null. Approved for Energization is not commercial operation; currency, final-cost status, measurement and individual submission times remain unknown. Do not sum cost columns.

Keep `cost_workbook.py` beside `server.py`. Existing bounded archive/XML protections apply; no new package is installed. The current November/October public workbooks passed separate decoder checks; the actual stdio upstream smoke is separate from synthetic tests. ERCOT attribution and data terms apply independently of the code license. [Product and access classification](https://www.ercot.com/mp/data-products/data-product-details?id=pg7-201-er).

## What is included

| Tool | Data | Credentials |
| --- | --- | --- |
| get_supply_demand | Raw dashboard supply, demand and forecasts | None |
| get_fuel_mix | Raw dashboard generation mix | None |
| list_public_reports | Official catalog with artifact links | ERCOT key and ID token |
| get_public_report | One filtered page from a catalog endpoint | ERCOT key and ID token |
| ercot_connection_status | Local configuration status | None |
| search_data_catalog | Saved public-audience EMIL metadata | None |
| list_dashboard_feeds | Allowlisted feed URLs and verification ledger | None |
| get_dashboard | One allowlisted raw dashboard feed | None |
| list_report_files | Public-classified report file links and metadata | None |
| get_settlement_point_prices | Bounded NP6-905-CD CSV/ZIP price rows | None |
| get_resource_outage_capacity | Bounded NP3-233-CD Outage Scheduler CSV/ZIP MW strings | None |
| get_transmission_interconnection_costs | Bounded public type 27292 XLSX costs with catalog report month | None |
| get_wind_power_actuals | Bounded NP4-733-CD CSV/ZIP generation and separate potential-output strings | None |
| get_solar_power_actuals | Bounded NP4-738-CD CSV/ZIP generation and separate potential-output strings | None |
| get_intra_hour_solar_forecasts | Bounded NP4-752-CD CSV/ZIP forecast rows with region, model and flags | None |
| get_intra_hour_wind_forecasts | Bounded NP4-751-CD CSV/ZIP forecast rows with region, model and flags | None |
| get_storage_report_provenance | Bounded Public storage PDF provenance; no numeric PDF parsing | None |

Responses preserve upstream JSON, source URL, fetch timestamp and cache state. Fetch time is not measurement time. Source timestamps must be checked before calling values current. Dashboard JSON is a website feed and may change independently of the documented Public API. The server does not silently substitute sample or stale data on failures.

## Windows setup

Install Python 3.12 or newer. Extract this folder somewhere permanent, for example `C:\SP33D\ercot-mcp`. In PowerShell:

```powershell
cd C:\SP33D\ercot-mcp
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe tests\protocol_smoke.py
```

A local MCP client that supports stdio can launch this configuration (replace paths with your actual extraction path):

```json
{
  "mcpServers": {
    "ercot": {
      "command": "C:\\SP33D\\ercot-mcp\\.venv\\Scripts\\python.exe",
      "args": ["C:\\SP33D\\ercot-mcp\\server.py"]
    }
  }
}
```

Restart that client after saving its configuration. A stdio server waits for protocol messages; running it alone does not show a dashboard.

## Linux/macOS setup

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python tests/protocol_smoke.py
```

Use the absolute `.venv/bin/python` and `server.py` paths in your client's equivalent MCP config.

## Optional detailed report access

Register at https://developer.ercot.com and follow ERCOT's authentication instructions. Set `ERCOT_SUBSCRIPTION_KEY` and `ERCOT_ID_TOKEN` in the server process environment or your local MCP client's secret configuration. Do not paste them into chat or commit them. A client's environment may differ from your terminal. ID tokens expire; this release requires replacing them manually. It does not store passwords or automatically renew tokens.

First call `list_public_reports`, then pass a returned product/artifact path to `get_public_report`. Example from ERCOT documentation: `np3-233-cd/hourly_res_outage_cap`. Use API Explorer for that endpoint's filter names. Query one page at a time using `page` and `size`; retain upstream pagination metadata. Prices, outages and forecast availability depend on the catalog and your access. No hardcoded price endpoint is claimed verified here.

## Local HTTP option

```sh
python server.py --transport streamable-http
```

Listens on `http://127.0.0.1:8000/mcp`. This is local only. Connecting ChatGPT from another device requires an accessible HTTPS deployment with authentication; that deployment and ChatGPT connector installation have not been performed. Do not expose this unauthenticated local service directly to the internet.

## Prompts to try

- Show ERCOT supply and demand, cite the measurement timestamps and source URL, and explain the next forecast peak.
- Show generation by fuel from ERCOT. Keep source units and check the data date.
- Find the catalog report for settlement-point prices, then retrieve the first page using its documented filters.
- Assess conditions for a mining load, stating what the available data can and cannot establish. Do not issue dispatch instructions.

## Scope and limitations

Read-only data retrieval. No power control, trades, dispatch, automated curtailment, subscriptions, background schedules or billing calculations. No private interconnection records. A grid-data connector alone cannot establish a site's approved capacity or eligibility.

Network requests have a 20-second timeout, no automatic retries, no redirects, an 8 MB decoded response limit, a 60-second cache and a 32-entry cache bound. Paths are restricted to ERCOT catalog components to prevent arbitrary URL fetches. Errors fail explicitly. Cache is process-local and is not a historical database. Returned JSON objects are isolated from cached source facts: caller edits cannot rewrite cached timestamps, forecast labels or values. Missing source timestamps stay missing; expired-cache request failures return errors rather than stale data. Isolation copies parsed JSON and adds memory overhead; it is not a process memory bound.

## Sources

- ERCOT public API overview: https://www.ercot.com/services/mdt/data-portal
- ERCOT API headers and report example: https://developer.ercot.com/applications/pubapi/user-guide/using-api/
- ERCOT API Explorer: https://apiexplorer.ercot.com
- Dashboard interpretation: https://www.ercot.com/gridmktinfo/dashboards/supplyanddemand
- Supply/demand feed: https://www.ercot.com/api/1/services/read/dashboards/supply-demand.json
- Fuel mix feed: https://www.ercot.com/api/1/services/read/dashboards/fuel-mix.json
- MCP: https://modelcontextprotocol.io/docs/develop/build-server

Dashboard demand excludes energy storage charging per ERCOT's description. Preserve this distinction when analyzing total grid load.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for tests and changes, [SECURITY.md](SECURITY.md) for vulnerability reporting, and [CHANGELOG.md](CHANGELOG.md) for release notes.

Optional live validation (performs two public network reads): `python tests/live_price_smoke.py`. Use `--evidence /path/to/evidence.json` to save provenance and counts. This is separate from mocked unit tests.

### Cache budget review

This branch proposes an estimated 64 MiB retained-result budget in addition to
the 32-entry cache. See [CACHE_BUDGET_REVIEW.md](CACHE_BUDGET_REVIEW.md) for
measurements, alternatives, admission behavior and accounting limitations.
The policy remains subject to review before merging.
Optional live outage validation (two public reads): `python tests/live_outage_smoke.py --evidence /path/to/evidence.json`. It runs an actual MCP call and remains separate from offline fixtures.

Optional real upstream cost validation: `python tests/live_cost_smoke.py --evidence /path/to/evidence.json`. It checks actual MCP discovery, a bounded public call and an explicit input error; mocked tests are not live evidence.

### Pure public wind-file decoder

`wind_report.parse_wind(content, limit=100)` validates the observed NP4-733-CD CSV/ZIP schema with bounded input and complete validation before truncation. It keeps interval-ending values, DST flags and signed numeric strings unchanged, with original ZIP/CSV hashes. GEN and HSL remain separate. It performs no network requests and is not an MCP tool.

```python
from pathlib import Path
from wind_report import parse_wind

result = parse_wind(Path("public-wind.zip").read_bytes(), limit=5)
print(result["total_rows"], result["returned_rows"], result["sha256"])
```

See [.agent/renewable-parser-contract.md](.agent/renewable-parser-contract.md) for official source attribution, observed schema, limits, access/terms notes and verification scope. ERCOT data terms apply separately from the code license.

### Public wind MCP tool

`get_wind_power_actuals(doc_id="", limit=100)` fetches the latest matching NP4-733-CD CSV variant among the 100 newest public file entries, or an explicitly listed ASCII numeric DocID. It requires Public audience and classification, uses per-document public-file filtering and downloads only from a fixed official ERCOT URL. Inputs are strict; booleans and fractional limits fail. Downloads are capped before buffer growth; redirects are not followed.

The result retains catalog metadata, publication/fetch times, original file hash and raw local interval-ending/DST fields. It validates the full bounded input before truncating returned rows. GEN and HSL remain separate; no UTC, curtailment, forecast-performance or unit inference is added. Network, format and access failures return explicit errors without sample or stale fallback.

Optional real integration check: `python tests/live_wind_smoke.py --evidence wind-live.json`. This performs a bounded upstream read through the actual stdio MCP server; offline tests alone do not validate upstream integration. Official source and data terms are documented in [.agent/renewable-parser-contract.md](.agent/renewable-parser-contract.md).


### Pure public solar-file decoder

`solar_report.parse_solar(content: bytes, limit: int = 100)` validates the observed NP4-738-CD four-column CSV/ZIP schema: `INTERVAL_ENDING,SYSTEM_WIDE_GEN,SYSTEM_WIDE_HSL,DSTFlag`. It performs no networking or filesystem writes and is not registered as an MCP tool. GEN and HSL remain separate generation and potential-output strings. Local interval-ending values and DST flags remain unchanged; no UTC, units, curtailment or operational outcome is inferred.

The decoder validates the complete input before truncating returned rows, preserving signed numeric lexemes, duplicate intervals, source order, original-byte and CSV SHA-256, and archive member. Limits: 2 MB input, 1 MB CSV, 1,000 data rows, 1,024 characters per field, 128 per numeric value, and a strict integer output limit of 1..1,000. Only UTF-8 CSV or one safe, non-encrypted stored/deflated ZIP CSV member is accepted. Schema drift, invalid dates/flags/numbers, malformed trailing rows and unsafe/oversized archives fail explicitly. This separate decoder preserves the existing wind contract; shared transport protections do not make the schemas interchangeable. No dependency was added.

Official source: https://www.ercot.com/mp/data-products/data-product-details?id=np4-738-cd . EMIL identifies Public audience and Public classification; actual existing report discovery filters per-document SecurityStatus P: https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId=13484 . Observed document 1313347582, published 2026-12-21T19:25:07-06:00, fetched 2026-12-22T01:26:55.385801+00:00: https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId=1313347582 . Original ZIP SHA-256 `b4df431b5da63d27c1219839d5d2120f454f9f6c6ff863b28c77779f03631532`; 12 rows. Publication and fetch times are separate from raw measurement intervals. The product-detail page could not be opened by the research browser this checkpoint; fresh official EMIL/catalog and original-file reads supplied the source evidence.

Eight offline regression methods cover provenance, signs, full-input validation, strict arguments, schema/encoding, dates/flags/numerics and archive boundaries. Separate source verification compared every cell of retained and freshly fetched official files, including a limit of one after validating all 12 rows. These are distinct from synthetic tests and do not establish a live solar MCP integration. ERCOT attribution and access/use terms apply separately from the code license; no authenticated API, paid access or token renewal is claimed.


### Public solar MCP tool

`get_solar_power_actuals(doc_id="", limit=100)` fetches NP4-738-CD (type 13484) through the accepted pure solar decoder. It requires saved Public audience and explicit Public classification, then the existing per-document SecurityStatus P filter. Selection is restricted to the latest 100 public entries, exact `PVGR5MINAVGACTNP4738_csv` variant, CSV/ZIP extension, report type and ASCII numeric DocID. An explicit identifier must be listed; arbitrary URLs and strict-input booleans/fractional limits fail.

Downloads use a fixed official ERCOT endpoint, 20-second timeout, no redirects and a 2 MB cap checked before buffer growth. Decoder expansion, schema and full-input validation limits above still apply. Results preserve document/catalog metadata, source URLs, publication/fetch times, original-byte and decoded-CSV hashes, raw local interval-ending/DST and signed GEN/HSL strings. Measurement time and units remain unspecified; no UTC, curtailment, forecast-performance or operation inference is added. Failures return explicit errors without sample or stale fallback. Keep `solar_report.py` beside `server.py`; no new dependency is needed.

Six new offline adapter methods test source gates, variant/identifier rejection, strict inputs, malformed source data, HTTP failures and exact/oversized stream buffers. Optional actual upstream validation: `python tests/live_solar_smoke.py --evidence solar-live.json`. This uses the real stdio MCP server and a bounded public read; mocked tests alone do not establish integration. The complete checkpoint passed 100 MCP and 24 Queue tests and actual discovery of 14 tools. Separate same-document reads matched original hashes and all five returned solar rows after validating all 12 source rows. No authenticated API/token-renewal validation is claimed. Official source, attribution and independent ERCOT access/use terms are documented in the pure decoder section above.


### Pure intra-hour solar forecast decoder

`forecast_report.parse_forecast(content: bytes, limit: int = 100)` validates the observed NP4-752-CD six-column CSV/ZIP schema. It performs no network requests or file writes and is not an MCP tool. It retains every raw IntervalEnding, Region, Value, Model, InUseFlag and DSTFlag field, source order, duplicates and signed finite numeric lexemes. It validates the full bounded input before output truncation and returns original-byte/CSV hashes and the archive member. No model selection, region/system aggregation, UTC conversion, units or realized outcomes are inferred. Unknown nonempty region/model labels remain source strings rather than being dropped.

Limits and explicit failure behavior: 2 MB input, one safe non-encrypted stored/deflated CSV ZIP member, 1 MB UTF-8 CSV, 1,000 validated rows, 1,024 characters per field, 128 per numeric value, and strict integer output limit 1..1,000. Plain CSV is also accepted. Eight regression methods cover provenance, flags, model/region retention, signed zero/exponents, midnight/repeated DST values, full validation beyond truncation, strict types, malformed data and archive/row boundaries. Retained and freshly fetched official files each contained 456 rows matching every original cell and hash; a limit of one returned one row after validating all 456.

Keep `forecast_report.py` beside code using this decoder. No dependency was added. Official sources, original publication/fetch times and hashes, attribution, independent ERCOT data terms, and verification limits are in [.agent/solar-forecast-contract.md](.agent/solar-forecast-contract.md). This parser does not validate authenticated API calls or token renewal. A later MCP adapter still requires source/document gates, transport limits and a real protocol/upstream check.


### Public intra-hour solar forecast MCP tool

`get_intra_hour_solar_forecasts(doc_id="", limit=100)` reads NP4-752-CD (type 21812) through the accepted six-column forecast decoder. It requires saved Public audience and explicit Public classification, then per-document SecurityStatus P filtering. It selects only the exact `INTRAHRSOLARFCASTNP4752_csv` variant among the 100 newest public entries, matching report type, CSV/ZIP extension and ASCII numeric DocID. Explicit identifiers must be listed; arbitrary URLs, booleans and fractional limits fail.

It uses a fixed official download endpoint, 20-second timeout, no redirects and a 2 MB stream cap checked before buffer growth. Full decoder validation precedes output truncation. It preserves source/catalog URLs, original-byte/CSV hashes, archive member, publication/fetch times, raw forecast intervals, Region, Model, Value, InUseFlag and DSTFlag. All model rows remain source facts; no model selection, regional/system aggregation, UTC conversion, units, forecast performance or realized output is inferred. Failures return explicit errors without sample or stale fallback. Keep `forecast_report.py` beside `server.py`; no new dependency was added.

Six new offline adapter methods cover public gates, listed identifiers/variants, strict inputs, malformed source files, HTTP errors and exact/oversized stream bounds. The actual stdio MCP server separately discovered 15 tools and retrieved a bounded public forecast. Independent same-document checks matched original hashes and every returned row after full source validation. Optional real upstream check: `python tests/live_forecast_smoke.py --evidence forecast-live.json`. Mocked tests are not live integration evidence. Official attribution, access/use terms and source limitations are in [.agent/solar-forecast-contract.md](.agent/solar-forecast-contract.md); ERCOT data terms apply separately from the code license. Authenticated API calls and token renewal remain unverified.

### Public intra-hour wind forecast MCP tool

`get_intra_hour_wind_forecasts(doc_id="", limit=100)` reads Public NP4-751-CD (type 16554) using the existing bounded six-column forecast decoder. It requires Public audience and explicit Public classification, then per-document public security filtering. It selects only the exact `INTRAHRWINDFCASTNP4751_csv` variant among the latest 100 public entries; explicit ASCII numeric identifiers must be listed. Downloads use a fixed official ERCOT URL, a 20-second timeout, no redirects and a 2 MB cap checked before buffer growth. All bounded source rows are validated before truncation.

Source URLs, original-byte/CSV hashes, archive member, publication/fetch times and raw IntervalEnding, Region, Value, Model, InUseFlag and DSTFlag are retained. Every model row remains separate; no model selection, aggregation, UTC conversion, units, forecast performance or reported-generation outcome is inferred. Failures return explicit errors without sample or stale substitution. Keep `forecast_report.py` beside `server.py`; no new dependency is needed. Six adapter regression methods cover source gates, strict inputs, malformed data, HTTP errors and stream boundaries. Actual 16-tool stdio discovery and a bounded public upstream call are separately verified; mocks alone are not live validation.

Run `python tests/live_wind_forecast_smoke.py --evidence wind-forecast-live.json` for optional real upstream validation. See [.agent/wind-forecast-contract.md](.agent/wind-forecast-contract.md) for primary sources, observed schema, access/use terms and verification limits. ERCOT data terms apply separately from the project's code license.

### Storage PDF provenance validation

`storage_report.inspect_storage_pdf` validates original PDF bytes against supplied Public-audience/Public-classified catalog metadata and a P-classified type-23794 PDF document. It returns the original SHA-256, actual size, fixed official source URLs and separate publication/listing/fetch times with `parse_status: unparsed`. It extracts no report date or numeric measurements. The signature check does not validate PDF structure.

`get_storage_report_provenance` now supplies bounded official listing/PDF retrieval through MCP. It selects the latest eligible report among 100 recent entries, or an explicit listed ASCII DocID, and calls this validator. Requests have 20-second timeouts, no redirects/retries and decoded listing/PDF caps of 1 MB/2 MB checked before buffer growth. The raw listing hash is included; no numeric PDF values or report date are extracted. The pure Python component alone is not a downloader or MCP tool. Its caller must select a listed document, enforce the 2 MB cap before buffering and retain original bytes. Supplied provenance is not independently authenticated by the component. See [.agent/storage-report-contract.md](.agent/storage-report-contract.md) for upstream evidence and the remaining adapter acceptance gates. ERCOT publishes the data; its access and data terms apply separately from this project’s code license. No new dependencies.

Run `python tests/live_storage_smoke.py --evidence storage-live.json` for an optional actual stdio MCP storage call. Mocked transport tests are separate from live validation. The tool does not archive PDF bytes on disk; retain raw source bytes separately when building a durable dataset.

### Public file-discovery gates

`list_report_files` requires strict positive integer report types and an integer limit of 1–100. It checks both Public audience and explicit Public classification before fetching. Each returned document must have SecurityStatus P, a bounded ASCII numeric identifier and a matching ReportTypeID. Malformed members and publication value types are excluded; malformed list populations fail explicitly. DocumentList null remains an empty listing.

Five synthetic transport regressions cover catalog gates, document identity/type/security, strict inputs, malformed populations and malformed members. These are separate from actual MCP and bounded upstream checks. Source metadata and publication strings remain unchanged for eligible documents. No dependencies were added.
