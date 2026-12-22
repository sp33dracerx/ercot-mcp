# Public intra-hour solar forecast source contract

Observed 2026-12-22T04:27:54.370342+00:00. This is a source/schema checkpoint, not a working forecast parser or MCP adapter.

## Official source and access

- Product: https://www.ercot.com/mp/data-products/data-product-details?id=np4-752-cd
- Public catalog: https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId=21812
- EMIL NP4-752-CD, report type 21812, Active, Public audience and explicitly Public classification; metadata updated 2026-02-09T20:25:14.720Z.
- Existing actual MCP file discovery applies the per-document SecurityStatus P filter. This read selected the listed exact CSV variant `INTRAHRSOLARFCASTNP4752_csv`; the XML variant was not downloaded.
- Observed document 1313396860, published 2026-12-21T22:27:00-06:00: https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId=1313396860
- Fetch started 2026-12-22T04:27:51.437274+00:00; completed 2026-12-22T04:27:54.370342+00:00.
- Original ZIP: 1535 bytes, SHA-256 `a780c984f728f1f1a14b00518645a77ffae56550566bf83c35c311ce0f1a94a9`.
- One CSV member: `cdr.00021812.0000000000000000.20261221.222700.INTRAHRSOLARFCASTNP4752.csv`; decoded CSV SHA-256 `3bdd2f32fdf3f1dec5f88db70d15dbdfdc341256253dbcdbe4c832aed7429b97`.

The official EMIL description identifies system-wide and solar-region intra-hour photovoltaic forecasts for the next two hours, at five-minute resolution. A research-tool open of the product detail page failed this checkpoint; the current official EMIL/catalog and bounded original-file reads supplied the evidence. Publication, retrieval and forecast interval times must remain distinct. ERCOT attribution and access/use terms apply independently of the project code license.

## Observed structure

Exact six-column header: `IntervalEnding,Region,Value,Model,InUseFlag,DSTFlag`.

The file contains 456 rows and 24 distinct interval strings, from `12/21/2026 22:30` through `12/22/2026 00:25`. These raw local strings were not converted to UTC. Six regional labels each have models A, B and C; SYSTEM_TOTAL has model S. In this file each of the 19 region/model combinations occurs 24 times, and the interval/region/model key is unique. This observation does not establish a permanent uniqueness, model-count or region-count contract for all history.

Preserve Region, Model, InUseFlag and DSTFlag separately. InUseFlag contains Y and N; the observed DSTFlag is N. Do not choose an in-use model, rank models, infer missing model outcomes, aggregate regions/models, or add SYSTEM_TOTAL to regional rows. The output is a forecast, not reported generation or a realized outcome. Measurement time and normalized units remain unspecified. No performance or curtailment calculation is supported by this single forecast file.

The existing four-column solar actual-output decoder rejected this six-column schema explicitly. Its transport/archive techniques may inform a future implementation; its schema must not be weakened to accept forecast rows.

## Bounded acceptance target

Before exposing any new MCP tool, implement and test a pure decoder with no networking or file writes. Require this exact header and six fields per row; retain every raw field, signed finite numeric lexeme, source order and duplicates. Validate the full input before output truncation. Preserve original ZIP and CSV hashes, member name and raw interval strings. Treat categorical model and region values as bounded source strings rather than silently dropping unfamiliar labels.

Initial bounds: 2 MB input, one safe non-encrypted stored/deflated CSV ZIP member, 1 MB expanded UTF-8 CSV, 1,000 validated rows, 1,024 characters per field, 128 characters for numeric lexemes and strict integer output limit 1..1,000. Reject unsupported archives, unsafe paths, malformed encoding/schema/rows, invalid calendar values and flags, nonfinite numbers and trailing malformed rows beyond a return limit. Bounds are deliberately finite; reject larger or changed files explicitly rather than claim complete historical coverage.

Tests must cover midnight and repeated DST local times, model/region rows and flags, signed zero and exponent strings, no implicit model selection or aggregation, full validation beyond truncation, and archive/row/field limits. Independently compare retained and freshly fetched public bytes before registration. Any later adapter must preserve Public audience/classification and per-document gates, listed ASCII DocIDs, fixed official URLs, bounded streams, timeouts, publication/fetch provenance and explicit failures. Synthetic tests cannot replace an actual MCP upstream check.

No new production tool, dependency, credential, authenticated API call or token-renewal mechanism was added by this research checkpoint.
