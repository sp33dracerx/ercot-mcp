# BIG DAWG PACK

A public-data coverage expansion for ERCOT dashboards and report discovery.

## What is actually included

- 425 public-audience ERCOT EMIL product metadata records captured from ERCOT's own website index. 424 explicitly carry a Public security classification; one lacks classification and is excluded from automatic report-file lookup.
- Eleven live-verified JSON dashboard feeds, covering supply/demand, PRC, generation outages, fuel mix, storage, combined wind/solar, system demand, ancillary services, DC ties, weather and system prices.
- A searchable MCP catalog, feed discovery, allowlisted dashboard retrieval and public-classified report-file discovery.
- A verification ledger containing source URLs, check timestamps, response sizes and outcomes.
- An OSINT source guide for historical prices, queue reports, disclosures, adequacy, transmission, policy, weather, plant data and company filings.

The original full website metadata index returned 5,916 entries with a mixture of audiences. Only public-audience records were retained. The saved metadata index is not a dump of underlying reports. Some products are inactive, unavailable, credential-dependent or metadata-only; consult each product page.

## Coverage status

| Layer | Status | Access |
| --- | --- | --- |
| Eleven dashboard JSON feeds | Live GET + JSON verified | Anonymous |
| EMIL public-audience metadata | Captured and searchable | Bundled snapshot |
| Public report file catalogs | GIS live-tested; generic connector included | Anonymous where ERCOT publishes files |
| API public-report catalog and filtered reports | Existing connector; user authentication untested | ERCOT subscription key + current ID token |
| NP6-905-CD CSV / single-CSV ZIP contents | Bounded MCP reader, live-tested | Anonymous public catalog-listed files |
| Other XLSX / ZIP / CSV report contents | File links discoverable; not parsed by MCP | Download and use a format-specific parser |
| GIS workbook processing | Separate open-source Queue Explorer | See linked project |
| Historical archives | Product-dependent | Public website or ERCOT Data Access Portal |
| PUCT / EIA / FERC / NOAA / SEC | Research source guide only | Not connected through this server |
| Private or restricted operational data | Not collected | No claim of access |

The website-listed lmpContourMap.json feed failed its HTTP check and is recorded as failed, not exposed as a working feed. Real-time settlement-point pricing and detailed locational data can be discovered separately through EMIL and the authenticated API; those payloads have not been tested here.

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
