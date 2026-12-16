# SP33D ERCOT MCP

Connect an MCP-compatible AI assistant to ERCOT supply/demand, generation fuel mix, and the authenticated public-report catalog. An independent open-source project by SP33D. Not affiliated with or endorsed by ERCOT.

Licensed under the MIT License. See [LICENSE](LICENSE). The license covers this project's code, not ERCOT data or third-party dependencies. ERCOT data access and use remain subject to ERCOT terms.

## BIG DAWG PACK

[Explore the pack](big_dawg_pack/README.md): 425 public-audience ERCOT product metadata entries, eleven verified dashboard feeds, searchable catalog tools, public report-file discovery, source checks and a broader OSINT research map. This is expanded documented coverage, not a claim to possess every ERCOT dataset.

New tools: `search_data_catalog`, `list_dashboard_feeds`, `get_dashboard`, `list_report_files`. Keep the `big_dawg_pack` folder beside `server.py` when installing.

## Public settlement-price file reader

`get_settlement_point_prices(doc_id="", limit=100)` reads the latest public CSV variant of report NP6-905-CD (type 12301). It checks the public catalog first, downloads only a listed DocID, then validates plain UTF-8 CSV or a ZIP containing one CSV. An explicit ID must appear among the 100 newest public entries. No API credentials are needed.

The response includes source/catalog URLs, retrieval and publication times, SHA-256, archive member, total/returned row counts and a truncation flag. All delivery fields, point metadata and price strings are preserved, including negative prices. DeliveryHour, DeliveryInterval and DSTFlag remain source values; they are not inferred UTC times. Consult ERCOT's specification for price units. No trading, dispatch or monetary calculations are performed.

Limits: 2 MB downloaded, 8 MB decompressed, one non-encrypted stored/deflated CSV member, 50,000 validated rows, at most 1,000 returned rows, exact seven-column schema and bounded fields. Unsafe member paths, arbitrary URLs, nonpublic/unlisted IDs, unsupported formats, malformed rows and schema drift fail explicitly. It is not a general ZIP/XLSX/XML parser. Keep `price_report.py` beside `server.py` when installing.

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
