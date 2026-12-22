# Public wind forecast source contract

The additive MCP tool reads NP4-751-CD, Intra-Hour Wind Power Forecast By Geographical Region, report type 16554. The official public EMIL index currently marks it Active, Public audience and Public classification. Discovery uses the existing per-document SecurityStatus P filter. Neither catalog presence nor a public audience alone permits a download without classification and document gates.

Primary sources:

- https://www.ercot.com/api/1/services/read/common/all-emil-items-search.json
- https://www.ercot.com/mp/data-products/data-product-details?id=np4-751-cd
- https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId=16554

The observed six columns are `IntervalEnding,Region,Value,Model,InUseFlag,DSTFlag`. The existing pure forecast decoder is reused without changing validation behavior. Its diagnostic now names the shared forecast schema. Each raw model/region row, signed finite numeric lexeme, flag, source order and duplicate is preserved. Unknown nonempty labels are retained. No model selection, regional/system aggregation, inferred UTC, units, forecast accuracy or realized outcome is added. The source metadata describes rolling two-hour, five-minute wind production potential; these remain forecasts.

Bounds: 2 MB original download checked before buffer growth; one safe, non-encrypted stored/deflated CSV ZIP member or plain UTF-8 CSV; 1 MB CSV; 1,000 validated rows; 1,024 characters per field; 128 per numeric value; strict integer output limit 1..1,000. Full validation precedes truncation. Arbitrary URLs, unlisted/non-ASCII IDs, wrong variants, restricted sources, redirects, malformed rows and oversized/unsupported archives fail explicitly. This is not a general archive parser.

Six offline adapter regression methods verify gates, provenance, input types, malformed data, HTTP failure and stream cap/closure. Separate actual stdio discovery and upstream retrieval, plus a bounded same-document original-hash and cell comparison, verify integration. A file snapshot does not guarantee future schema stability. No authenticated API call or token renewal is claimed.

ERCOT is the upstream data source. ERCOT access/use terms apply independently of the MIT license for original project code. No paid access, credentials, permission changes or extra dependency was introduced.

Observed source evidence:

- Document 1313477422; published 2026-12-22T03:22:00-06:00.
- Original URL: https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId=1313477422
- Fetch started 2026-12-22T09:28:15.398648+00:00; completed 2026-12-22T09:28:16.800412+00:00. These are separate from raw forecast intervals.
- Original SHA-256: e12e9e62f3556ca4f3e8591f67543c5874dfaf8695c691ae8e012edff17d07d4; CSV SHA-256: f429ace94f262f453d114da376913b1f1fbb59db7bfc4adc24a1be429774e784.
- 384 source rows; all cells matched the pure decoder, including limit one after full validation.
