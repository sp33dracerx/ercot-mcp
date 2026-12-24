# Public storage report adapter acceptance contract

This is a source and implementation contract. `storage_report.py` supplies a pure provenance validator with boundary tests; the pure validator does not authenticate supplied metadata or parse PDF values. `get_storage_report_provenance` now retrieves one bounded official listed PDF through MCP and returns explicit unparsed provenance, including the original listing and PDF hashes. It does not archive raw bytes on disk. No authenticated API call or token renewal was validated. Existing product dependencies are unchanged.

## Primary sources checked 2026-12-23

- Product metadata: https://www.ercot.com/mp/data-products/data-product-details?id=NP4-765-ER
- Public listing: https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId=23794
- Signed dashboard semantics: https://www.ercot.com/gridmktinfo/dashboards/energystorageresources
- API release history: https://developer.ercot.com/applications/pubapi/relnotes/

ERCOT identifies NP4-765-ER/type 23794 as a daily Public-audience, Public-classified PDF summary. The developer release history lists historic-file support; that does not establish a tested authenticated integration. The dashboard describes five-minute averages of telemetered MW: discharge positive, charging negative, net their sum. These dashboard conventions must not be imposed on every PDF field.

## Bounded live document evidence

One matching listing entry with SecurityStatus P was selected; one PDF was downloaded from the fixed official host. Its metadata and original bytes were retained privately with the source-check ledger.

| Field | Observed value |
| --- | --- |
| DocID | 1313977181 |
| Source | https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId=1313977181 |
| Report date printed on page 1 | 2026-12-22 |
| Publication timestamp from listing | 2026-12-23T08:49:27-06:00 |
| Fetch started | 2026-12-23T18:30:06.171920+00:00 |
| Fetch completed | 2026-12-23T18:30:17.802955+00:00 |
| Original bytes / pages | 161556 / 5 |
| SHA-256 | acb82409f333ae147ff389516e99c911ecb111928d5e87ae302f43dfceef9b94 |

Text extraction and page-1 rendering were inspected. The extractor warned about a non-zero-indexed cross-reference table; rendering succeeded. This single file does not establish compatibility with other PDFs, revisions or dates.

## Semantics and counterevidence

The PDF displays positive charge magnitudes in its summary; its net field separately identifies positive discharge and negative charge. Its displayed peak-hour components are 6,659 MW discharge and 173 MW charge, while the independently reported net is 6,487 MW. Subtracting the displayed components gives 6,486 MW. Preserve the three source values; the reason for the difference is unknown. Do not silently force arithmetic equality or relabel a charge magnitude as signed telemetry.

Keep MW, MWh and percentages distinct. Preserve raw hour-ending labels and clock strings; the inspected page does not supply per-value UTC offsets or a complete DST convention. A report date is not a measurement instant. Keep historical records separate from current-day summaries. Installed and total capacity use different populations; the PDF footnotes describe commercial-operability estimation using RIOO dates for installed capacity. That aggregate estimate does not prove any individual project's commercial operation or reconcile directly with GIS queue capacity.

## Proposed observable acceptance gates

1. Reuse Public audience plus explicit Public classification and per-document P gates. Require type 23794, listed ASCII numeric DocID and PDF extension. Reject arbitrary URLs and unlisted identifiers. Select at most one eligible entry from a bounded listing; explicit IDs must remain inside that listing.
2. Fixed ERCOT download host, no redirects or retries, 20-second request timeout, maximum 2,000,000 decoded bytes checked before buffer growth. Preserve original bytes/hash, listing URL/hash, publication and fetch timestamps. A declared size is advisory; enforce the actual stream cap.
3. First implement provenance-only PDF retrieval/discovery. Return source metadata, PDF format and explicit unparsed status; never fabricate numeric rows. Do not treat PDF text as trusted instructions or execute embedded actions. Numeric extraction requires a separately reviewed, resource-bounded parser and fixtures from additional official dates.
4. Any later scalar decoder must preserve raw labels, values, units, section/page and footnote references. Test positive charge magnitudes, negative net, independent reported net, zero values, duplicate/missing labels, malformed units, historical/current separation and the observed arithmetic mismatch. Reject unsupported layouts explicitly; no guessed OCR/chart reconstruction.
5. Do not derive MWh from MW, UTC from an unqualified clock, physical resource identity from an aggregate, or operational approval from a modeled capacity. Keep calculations separately labeled with assumptions; forecasts remain forecasts.
6. Before registering an MCP adapter, run all relevant behavior tests, actual stdio discovery/calls and one bounded upstream call. Independently compare the returned original-byte hash and source fields. Mocked transport tests and this contract are not live adapter validation.

ERCOT is the source publisher. Its data and access terms apply separately from the repository's code license. Preserve required attribution; no restricted reports, new accounts or paid access are authorized by this contract. The existing locational-map exclusion and external-source guide limitations remain unchanged.
