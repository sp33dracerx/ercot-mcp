# Public-source research map

This is a research guide, not a claim that every source has been ingested. Source availability, access conditions and publication intervals vary. Prefer primary documents; keep filing IDs and source periods. Code connectors currently cover ERCOT dashboard JSON and report-catalog discovery only.

| Research need | Primary source | What to retrieve / limits |
| --- | --- | --- |
| Complete discovery starting point | https://www.ercot.com/mp/data-products | ERCOT EMIL product metadata; filter public audience and check security classification |
| API documentation | https://developer.ercot.com/applications/pubapi/user-guide/using-api/ | Report catalog and artifact paths; subscription key and current ID token required |
| Archived report access | https://www.ercot.com/services/mdt/data-portal | Data Access Portal and public API entry points; product-specific retention |
| Current grid indicators | https://www.ercot.com/gridmktinfo/dashboards | Eleven working dashboard feeds in verification.json; schemas are website implementation details |
| System conditions | https://www.ercot.com/gridinfo/csc/index | Operating data and source definitions; do not treat snapshots as forecasts |
| Wholesale market data | https://www.ercot.com/mktinfo | DAM / real-time prices, ancillary services and settlements; delayed disclosures differ from live prices |
| Load and forecasts | https://www.ercot.com/gridinfo/load | Actual load, weather zones, load forecasts; publication period and forecast vintage matter |
| Historical hourly loads | https://www.ercot.com/gridinfo/load/load_hist | Yearly source files; check units and daylight-saving transitions |
| Generation / renewable output | https://www.ercot.com/gridinfo/generation | Wind/solar actuals and forecasts, outages, resource data |
| Resource adequacy | https://www.ercot.com/gridinfo/resource | MORA, CDR, GIS and capacity trend workbooks; retain scenario definitions |
| Generation queue | https://www.ercot.com/mp/data-products/data-product-details?id=PG7-200-ER | GIS report type 15933; Large/Small Gen, inactive and cancellation sheets have different populations |
| Interconnection costs | https://www.ercot.com/mp/data-products/data-product-details?id=pg7-201-er | Report type 27292; costs are not necessarily published every month |
| Queue parsing code | https://github.com/sp33dracerx/ercot-queue-explorer | Independent SP33D parser, monthly comparison and signed-MW reconciliation |
| Grid planning | https://www.ercot.com/gridinfo/planning | Planning studies and project materials; study alternatives are not approvals |
| Transmission | https://www.ercot.com/gridinfo/transmission | Public transmission planning inputs; some network details require authorized access |
| Large-load process | https://www.ercot.com/services/rq/large-load-integration | Public program entry point; consult applicable guides and official publications |
| Large-load working group | https://www.ercot.com/committees/tac/llwg | Meeting agendas, materials and public queue updates; documents are period-specific |
| Market notices | https://www.ercot.com/services/comm/archives | Operational, regulatory and data-publication changes |
| Rules and revisions | https://www.ercot.com/mktrules | Protocols, Planning Guide and revision history; separate proposals from effective rules |
| PUCT filings | https://interchange.puc.texas.gov/ | Search docket/control number, filing date, item number and party; read primary filings |
| PUCT public material | https://www.puc.texas.gov/ | Open meetings, rules and orders; final orders differ from stakeholder submissions |
| Plant and generator inventory | https://www.eia.gov/electricity/data/eia860/ | EIA-860 operating/planned generators; plant IDs are not ERCOT INR IDs |
| Monthly plant updates | https://www.eia.gov/electricity/data/eia860m/ | EIA-860M monthly updates; confirm status and release date |
| Plant generation and fuel | https://www.eia.gov/electricity/data/eia923/ | EIA-923 generation, fuel and operations; reporting lag applies |
| EIA programmatic data | https://www.eia.gov/opendata/ | Electricity and balancing-area series; API credentials/limits apply |
| FERC utility forms | https://www.ferc.gov/general-information-0/electric-industry-forms | Form 714 and other utility reporting; coverage differs by respondent and form |
| FERC transactions | https://www.ferc.gov/power-sales-and-markets/electric-quarterly-reports-eqr | Electric Quarterly Reports; do not assume all ERCOT contracts or trades appear |
| Company disclosures | https://www.sec.gov/edgar/search/ | SEC filings and exhibits for listed developers/miners; asset announcements need corroboration |
| Weather observations | https://www.ncei.noaa.gov/ | NOAA weather/climate datasets; match station/timezone and observation period |
| Forecast weather | https://www.weather.gov/documentation/services-web-api | NWS API documentation; weather is an input, not a grid-supply guarantee |
| Environmental permits | https://www.tceq.texas.gov/ | Texas permit and compliance source documents; permit alone does not establish construction or operation |
| County boundaries | https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html | Census boundary files; county centroids are not project sites |

## Reproducible project evidence ledger

For each company/site claim record: subject name, asserted claim, official project identifier, source URL, document title, publisher, publication date, effective/as-of date, page/section, extracted evidence, unit, access method, and verification outcome. Use `reported`, `corroborated`, `contradicted`, or `unresolved`. Keep calculations separate from source statements. Never promote a press release to an official grid approval.

## Gaps requiring further work

Full historical archive backfills; XLSX/ZIP/CSV parsing inside MCP; updated live source-unit validation; large-load report discovery where not represented in the saved public EMIL snapshot; authenticated API integration tests; official queue-history identifier reconciliation; EIA-to-ERCOT crosswalks; source-specific PUCT/SEC/NOAA adapters. These are documented gaps, not completed connectors.
