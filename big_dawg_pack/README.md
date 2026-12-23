# BIG DAWG PACK

A public-data coverage expansion for ERCOT dashboards and report discovery.

## Refresh downloader buffer checkpoint: 2026-12-16

`refresh_catalog.py` now checks the prospective decoded-response size before
appending a chunk. Previously the retained buffer could exceed its configured
cap before rejection. The existing limits remain 50 MB for the website index
and 8 MB for each dashboard; source audience/classification gates, hashes and
explicit errors are unchanged. No dependency or tool signature changed.

Two offline regression methods cover oversized first/later chunks, rejection
before retained-buffer growth, stream closure, an unread tail and acceptance
exactly at the cap. Both oversized subcases retained five bytes with a four-byte
fixture cap before the repair; they now stay within the cap. These are simulated
decoded chunks, not live integration or process-memory measurements. A chunk
already exists when the helper receives it; HTTP decoding, parser objects and
allocator overhead are outside this retained-buffer bound.

All 40 MCP tests and actual eleven-tool stdio smoke passed after the repair.
The real modified refresh script retained the same 423 public-audience entries
and checked eleven JSON feeds successfully; the locational-map404 stays excluded.
The separate Queue refresh found no November/October workbook change. Its 24
tests and JavaScript checks passed, and four hosted assets matched current source
bytes. Separate real MCP price/outage calls validated 1,155/192 rows. Mocked
resource tests remain distinct from these bounded live reads.

A new scheduled Actions run in each repository passed and published its own
runtime report, independently verified from logs, commit scope and exact source
bytes. Those runs predate this repair: MCP ran 38 tests, Queue ran 24, and both
ran 17 harness rejection tests. This engineering run's 40-test result is separate.
One new scheduled event establishes later execution, not reliable hourly cadence.
Queue's domain heartbeat remains stale because its publication route is still
policy-blocked; its passing product checks do not refresh that heartbeat.

This local ordering repair was established by source inspection and failing
resource regressions; additional web research would not prove that invariant.
Live primary sources remain the official index and allowlisted dashboard URLs
recorded in the verification ledger and current domain checkpoint. ERCOT data
terms remain separate from the code license. No private report data, personal
credits, credentials or permissions were added; required notices are unchanged.

Next: verify the next scheduled runtime executes the new 40-test suite and
publishes matching bytes; continue official source rollover checks and preserve
monthly histories. Do not repeat manual dispatch as a substitute for scheduling.

## What is actually included

- 423 public-audience ERCOT EMIL product metadata records captured from ERCOT's own website index. 422 explicitly carry a Public security classification; one lacks classification and is excluded from automatic report-file lookup.
- Eleven live-verified JSON dashboard feeds, covering supply/demand, PRC, generation outages, fuel mix, storage, combined wind/solar, system demand, ancillary services, DC ties, weather and system prices.
- A searchable MCP catalog, feed discovery, allowlisted dashboard retrieval and public-classified report-file discovery.
- A verification ledger containing source URLs, check timestamps, response sizes and outcomes.
- An OSINT source guide for historical prices, queue reports, disclosures, adequacy, transmission, policy, weather, plant data and company filings.

The current full website metadata index returned 5,921 entries with a mixture of audiences, fetched on 2026-12-16 at 18:29 UTC. Only 423 public-audience records were retained. The verification ledger records the original index SHA-256 and retrieval time; these are not product publication or measurement times. Two previously included legacy entries, NP6-651-M and NP6-652-M, are absent from this index. Absence does not establish cancellation, changed permissions or an effective retirement date. NP6-653-M remains listed; the earlier product descriptions identify it as their successor. The saved metadata index is not a dump of underlying reports. Some products are inactive, unavailable, credential-dependent or metadata-only; consult each product page.

## Coverage status

| Layer | Status | Access |
| --- | --- | --- |
| Eleven dashboard JSON feeds | Live GET + JSON verified | Anonymous |
| EMIL public-audience metadata | Captured and searchable | Bundled snapshot |
| Public report file catalogs | GIS live-tested; generic connector included | Anonymous where ERCOT publishes files |
| API public-report catalog and filtered reports | Existing connector; user authentication untested | ERCOT subscription key + current ID token |
| NP6-905-CD CSV / single-CSV ZIP contents | Bounded MCP reader, live-tested | Anonymous public catalog-listed files |
| NP3-233-CD CSV / single-CSV ZIP contents | Bounded MCP outage-capacity reader, live-tested; scheduler records, not observed telemetry | Anonymous public catalog-listed files |
| Other XLSX / ZIP / CSV report contents | File links discoverable; not parsed by MCP | Download and use a format-specific parser |
| GIS workbook processing | Separate open-source Queue Explorer | See linked project |
| Historical archives | Product-dependent | Public website or ERCOT Data Access Portal |
| PUCT / EIA / FERC / NOAA / SEC | Research source guide only | Not connected through this server |
| Private or restricted operational data | Not collected | No claim of access |

The website-listed lmpContourMap.json feed failed its HTTP check and is recorded as failed, not exposed as a working feed. The NP6-905-CD public CSV price reader has been tested live. Authenticated price/report calls and detailed locational payloads remain unverified; public file parsing does not validate authenticated API access.

## Use through MCP

1. `search_data_catalog(query="settlement point")` finds products and their report-type IDs.
2. `list_report_files(report_type_id=12301, limit=5)` discovers currently listed public files for settlement-point prices. Availability depends on ERCOT's current catalog.
3. `list_dashboard_feeds()` displays supported feeds and verification evidence.
4. `get_dashboard(feed="generation-outages")` returns raw JSON with provenance.
5. For authenticated historical data, discover actual catalog artifact paths with `list_public_reports()` and use `get_public_report()` with documented filters.

Examples of catalog report types: GIS 15933; GIS interconnection costs 27292; real-time settlement-point prices 12301; day-ahead settlement-point prices 12331; hourly outage capacity 13103; 60-day DAM disclosures 13051; 60-day SCED disclosures 13052. These IDs came from ERCOT's index, not inferred paths. Some publicly listed report types may have no currently available public files.

## Interpretation rules

- MW is power; MWh is energy. Preserve source units and interval length.
- A fetch timestamp is not a measurement timestamp. Always inspect upstream timestamps.
- Dashboard system demand excludes storage charging per ERCOT's dashboard notes. Negative battery output indicates net charging; negative DC-tie flow indicates imports under ERCOT's stated convention.
- PRC is not a prediction of battery duration or household outage timing.
- Proposed generation, permitted generation, synchronized generation and commercial operation are distinct.
- A company announcement, land purchase or queue entry does not prove firm power rights, energization or Batch Zero eligibility.
- Large-load evidence must come from the actual public report, filing or official statement; do not reverse-engineer private customer identities from aggregate totals.
- Data source and publication period travel with every claim. Distinguish reported facts, calculations and assumptions.

## Refresh and contributions

Run `python big_dawg_pack/refresh_catalog.py` from the repository root to refresh the public metadata snapshot and dashboard verification ledger. It fails rather than replacing data when the upstream schema changes or public metadata is empty. Report-file contents are not downloaded. No periodic job or API credential renewal is configured.

Contribute source links, format adapters, reproducible validation and documented coverage gaps. Do not claim completeness over every ERCOT dataset. Include data period, endpoint, retrieval time, authentication requirements, license/terms and a small test with each new connector.

## License

MIT covers original code and documentation. ERCOT and other providers retain their applicable data terms and third-party rights. No source provider affiliation is implied.

## Settlement-price reader

`get_settlement_point_prices` validates and reads public CSV/ZIP variants of NP6-905-CD. See the root README for limits and provenance. Other report formats remain unsupported.

The first real MCP price retrieval is recorded in [settlement_price_verification.json](settlement_price_verification.json), including document publication time, URLs, SHA-256 and row counts. It is a bounded validation record, not a continuously current price snapshot.
