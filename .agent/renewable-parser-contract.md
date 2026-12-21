# Public wind report parser contract

Research checkpoint: 2026-12-21T20:30:29.886253+00:00. The pure decoder below implements this observed schema. A network-facing renewable MCP tool is not yet exposed.

## Source and scope

- Official product: https://www.ercot.com/mp/data-products/data-product-details?id=NP4-733-CD
- Primary context: https://www.ercot.com/gridinfo/generation
- Public catalog: https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId=13071
- Report type 13071, EMIL np4-733-cd. Current EMIL and product page identify Public audience, Public classification and Active status. Existing MCP discovery also requires per-document SecurityStatus P.
- Observed document: 1313265882, published 2026-12-21T14:25:28-06:00.
- Download: https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId=1313265882
- Fetch started 2026-12-21T20:30:27.248354+00:00; completed 2026-12-21T20:30:29.886269+00:00.
- Original ZIP: 637 bytes; SHA-256 `d0917d827ea483eb634c308d1a68bdd34c9664ff9bf324fce2f83370a9ece6fe`.
- One CSV member, 12 rows; raw interval-ending values 12/21/2026 13:25 through 12/21/2026 14:20. These local source strings were not converted to UTC. Publication and retrieval times are separate.

## Observed columns

`INTERVAL_ENDING,SYSTEM_WIDE_GEN,LZ_SOUTH_HOUSTON,LZ_WEST,LZ_NORTH,SYSTEM_WIDE_HSL,DSTFlag`

The product describes five-minute average wind generation and potential output over a rolling historical hour. GEN and regional generation fields must remain distinct from HSL potential. Do not label potential as produced output or subtract the fields to assert curtailment. One workbook/CSV observation does not establish every historical schema or DST transition.

## Acceptance before implementation

Use a pure parser with no network or file writes. Require the exact header; reject malformed row widths, oversized fields, invalid timestamps/flags and nonfinite numeric lexemes. Validate the complete bounded input before limiting returned rows. Preserve signed numbers as original strings, interval-ending strings, DSTFlag, original ZIP hash and member name. Do not infer UTC or units from a filename.

Bound compressed input to 2 MB, one safe CSV member, 1 MB expanded input and 1,000 rows. Reject traversal, duplicate or multiple members, encryption and unsupported compression before expansion. Test valid data, zero and negative values, malformed trailing rows beyond the output limit, nonfinite values, wrong headers, row limits and archive bounds. Resolve interval-ending and DST semantics against primary documentation before adding any timezone conversion.

Verify a decoder separately against this retained original ZIP and a bounded current official file. A later MCP adapter must retain Public audience/classification and per-document gates, fixed official download URLs, timeouts, stream caps, source publication/fetch times and explicit errors. Authenticated API integration remains unverified.

ERCOT data access and use terms apply separately from the repository code license. No credentials, paid access, new dependencies or account changes were used for this research.

## Verified pure decoder

`wind_report.parse_wind(content: bytes, limit: int = 100)` now accepts plain UTF-8 CSV or one safe CSV ZIP member. It performs no network requests or filesystem writes. It validates all source rows before applying the output limit, preserving numeric lexemes, interval-ending strings, DST flags, source order, duplicate local intervals and separate GEN/HSL columns. Returned provenance includes SHA-256 of the original bytes and CSV payload, plus the archive member name.

Eight regression methods cover raw/ZIP parity, hashes and signed zero, full validation beyond truncation, strict argument types, schemas/encoding/width, dates/flags/numeric failures, row/expansion boundaries and unsafe/encrypted/unsupported archives. The complete MCP repository suite has 80 tests. Actual stdio MCP remains 12 tools; this decoder is not registered as a tool.

Separate live-source verification decoded the retained research ZIP and a freshly discovered public CSV ZIP. Each had 12 rows matching every original CSV cell; a limit of one returned one row after validating all 12. The private maintenance evidence retains each document's original publication and fetch times and original bytes. Synthetic rejection tests do not establish upstream behavior.

Limits remain 2 MB compressed input, 1 MB CSV, 1,000 data rows, 1,024 characters per field and 128 characters per numeric lexeme. A future adapter still needs fixed-source download gates, bounded stream reads, publication/fetch provenance, explicit failures and a real protocol integration check. No timestamp conversion, curtailment calculation, forecast comparison or new dependency was added.
