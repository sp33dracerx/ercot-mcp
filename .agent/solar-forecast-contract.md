# Public intra-hour solar forecast source contract

Observed 2026-12-22T04:27:54.370342+00:00. This source/schema checkpoint is implemented by the pure decoder below; a bounded forecast MCP adapter is now registered as documented below.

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

The original research checkpoint added no production tool, dependency, credential, authenticated API call or token-renewal mechanism.

## Verified pure decoder

`forecast_report.parse_forecast(content: bytes, limit: int = 100)` implements the bounded contract above. It retains all six source fields, every model/region row and both flags without selecting, aggregating or deduplicating. Categorical fields must be nonblank bounded strings; their labels are not restricted to one observed set. Both flags require Y/N. Numeric Value remains its original finite lexeme. Complete input validation precedes truncation. Original ZIP/CSV hashes and member provenance are returned; local intervals are unchanged.

Eight regression methods cover raw/ZIP parity, source hashes, signed zero and exponent strings, unknown model/region labels, retained non-in-use rows, midnight and repeated-DST local strings, strict input/limit types, malformed fields/flags/numerics and trailing rows, plus row and archive bounds. The complete suites passed 108 MCP and 24 Queue tests. Actual stdio MCP discovery remains 14 tools; this decoder is not registered.

Separate verification compared all 456 rows of the retained research file and a freshly discovered Public CSV ZIP with every original cell and hash. A limit of one preserved its original row while still validating all 456. Original source publication/fetch times remain in the private maintenance evidence; they are not replaced by the implementation check time. Synthetic tests do not establish upstream integration.

No new dependency, normalized units, model-selection rule, UTC conversion, performance calculation or realized-outcome claim was added. The fixed 1,000-row cap is an implementation limit, not a claim that all historical files fit. A future adapter must retain all public gates and pass independent live MCP validation.

## Verified bounded MCP adapter

`get_intra_hour_solar_forecasts(doc_id="", limit=100)` wraps the pure decoder. It retains saved Public audience/classification and per-document SecurityStatus P gates, exact CSV variant selection within 100 recent entries, ASCII numeric listed DocIDs, fixed official URLs, 20-second timeout, no redirects and a 2 MB buffer cap checked before append. Decoder limits still apply. Every region/model/value/flag and raw local forecast interval remains unchanged; publication/fetch provenance and original-file/CSV hashes are retained. No model selection, aggregation, UTC conversion or realized-outcome inference is added.

Six new offline adapter regression methods passed. Actual protocol discovery now contains 15 tools and rejects malformed paths, non-ASCII identifiers, boolean and fractional limits. A real upstream forecast call validated 456 rows and returned five; independent bounded reads matched its original hash and returned rows. The complete suites passed 114 MCP and 24 Queue tests. Optional live check is `python tests/live_forecast_smoke.py --evidence forecast-live.json`; synthetic tests alone do not validate integration.

Historical sections above describe the preceding pure-decoder checkpoint. No dependency, paid access, account, permission, authenticated API or token-renewal change was introduced by the adapter. Both the project code license and independent ERCOT data access/use terms remain applicable to their respective materials.
