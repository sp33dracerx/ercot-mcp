# Public interconnection-cost parser contract

Implementation checkpoint, 2026-12-21. `cost_workbook.py` implements container preflight and bounded raw cell decoding. The pure observed-layout row decoder is now implemented; the public-file MCP adapter is implemented. Separate live checks cover two public XLSX files; synthetic tests are offline evidence only.

## Purpose and evidence

Provide bounded, read-only access to the original cells in ERCOT report type 27292. Preserve reporting month separately from each row's approval date. A file's month must not filter out older approval dates or imply commercial operation.

The November 2026 workbook, document 1305375654, was published 2026-12-01T14:23:56-06:00. Its SHA-256 is `a3767c1302cdcccc34ac897b5d9127d9d58562627dbd499e0b8f28a121e5ad09` (19,768 bytes; originally retrieved 2026-12-18T10:26:26.088474+00:00). It has three project rows with July/August approval dates. These are observed source facts, not evidence of cancellation, operation, reporting error or final costs.

Current Planning Guide section 5.2.8.4 allows initial cost submissions within 90 calendar days after the energization month ends, requires final-cost updates, and uses information received from TSPs in the prior month for monthly GIS reporting. The Resource Adequacy page and workbook description instead describe energization during the previous/reporting month. Preserve this discrepancy: individual submission dates and final-cost status have not been verified. Do not infer them from the filename.

Sources:

- [Public product and classification](https://www.ercot.com/mp/data-products/data-product-details?id=pg7-201-er)
- [Public file catalog](https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId=27292)
- [Observed workbook](https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId=1305375654)
- [Current Planning Guide index](https://www.ercot.com/mktrules/guides/planning/current), Section 5 listed December 1, 2026
- [Section 5 document](https://www.ercot.com/files/docs/2025/12/01/05-120126.docx), SHA-256 `873ba7486a4357e0ac193feaaea7db336d0f838897e310bc2634ae7a276470ff`, retrieved 2026-12-21T03:26:35.374853+00:00
- [Resource Adequacy description](https://www.ercot.com/gridinfo/resource)

## Proposed input and output

Reuse existing Public-audience and explicit Public-classification gates, then require public document security in the recent official catalog. Select the latest listed XLSX or an explicit listed numeric document ID. Never accept caller URLs, private reports or arbitrary archive members.

Require the observed sheets `Report Info` and `Transmission Interconnect Cost`. Locate exactly one nine-column header within a bounded prefix. Preserve these source labels and their order:

1. INR
2. Project Name
3. Interconnecting Entity
4. POI Location
5. County
6. Approved for Energization
7. Total Cost of Interconnection
8. Contribution in aid of construction (CIAC)
9. Above-allowance costs

Return source/catalog URLs, document metadata, original-file hash, fetch and publication times, workbook reporting month, sheet and row numbers, total validated rows, returned rows and truncation. Keep date values, workbook date system, cell types and number formats available so conversion is explicit. Preserve zero, signed and missing numeric values distinctly. Decimal representations must avoid binary-float rounding. Missing or 1900 placeholder dates remain null with a reason. Preserve identifiers without inventing crosswalks or deduplicating revisions.

Do not add cost columns together, infer currency units absent source evidence, classify costs as final, or turn approval dates into energization or commercial-operation outcomes. Submission time and measurement time remain unknown unless explicitly supplied by the source.

## Proposed bounds and acceptance

Before implementation, confirm limits against another official workbook. Initial proposed ceilings: 2 MB download, 8 MB total expanded XLSX content, 64 ZIP members, 1,000 data rows, nine columns and 2,048 characters per cell. These constrain retained input, not total process memory. Validate every data row before applying the output limit.

Reject encrypted/unsupported archives, traversal or duplicate member names, XML entities/DTDs, external relationships, macros, formulas, nonfinite numbers, unexpected sheets/headers and schema drift. Never evaluate workbook content or follow external links. Fail explicitly without sample or stale substitutions.

Required regression cases: the observed multi-month rows; zero/signed/missing costs; exact decimal handling; placeholder dates and both Excel date systems; duplicate INR rows; revision metadata; formulas/external links; malformed archives/XML; each byte/row/field boundary; schema drift; nonpublic/unlisted document IDs; and truncation with an invalid later row. Synthetic tests are offline evidence only.

Release acceptance requires the full repository suite, actual MCP initialize/discovery/call/error smoke, one bounded upstream XLSX call with retained hashes and timestamps, and independent remote-byte verification. Confirm dependency/license implications before choosing a parser library. Keep ERCOT attribution and data terms separate from the code license.

Implementation follows the staged acceptance checks below; MCP exposure remains a separate task.

## Implemented raw-cell stage

Call `read_cost_workbook_cells(content)` with XLSX bytes after enforcing the public catalog and document-security gates. It returns the original-file hash, two named sheets with row/cell references, raw numeric lexemes, resolved text, style indices, number-format metadata and the 1900/1904 date system. It uses only the Python standard library and does not fetch files.

Bounds are 1,020 rows and nine columns per sheet, 2,048 characters per cell/string, 9,180 shared strings and 256 styles/custom formats, in addition to container limits. Duplicate row/cell references, invalid string/style indices, nonfinite numeric cells and unsupported cell types fail explicitly. Blank numeric cells remain null; zero and signed values remain source text. Date serials, including possible 1900 placeholders, remain raw and must not be displayed as validated dates.

Eight raw-cell regression methods cover exact numeric text, missing/zero values, shared/inline strings, text limits, both date systems, cell/row boundaries, styles and worksheet relationships. The existing nine container methods remain. The current public workbook passed separate bounded raw-cell decoding. This does not establish cost-row schema, reporting-month reconciliation, currency, date interpretation, final costs or commercial operation.

## Implemented observed-row stage

`read_cost_workbook_rows(content, limit=100)` validates the exact nine-column header within rows 1–20 and up to 1,000 nonblank project rows after it. It retains duplicate INR rows, original cells/style metadata and exact numeric cost lexemes; zero, signed and missing costs stay distinct. Numeric text in a cost cell fails explicitly. Every row is validated before output truncation (integer limit 1–1,000).

Approval dates require nonnegative whole-day numeric serials. Conversion explicitly uses the workbook's 1900/1904 date system; all serials from 0 through 366 in the 1900 system return null with `1900_placeholder`, including Excel's fictitious leap day. Missing dates return null with `missing`. Fractional, negative and calendar-overflow serials fail. This is a project placeholder policy, not a claim that all historical 1900 dates are invalid. Converted dates retain their source label, Approved for Energization; they are not commercial-operation outcomes.

The workbook supplies no explicit reporting-month field. This pure function therefore returns `reporting_month=null` with a catalog-provenance reason. Callers must retain the public catalog's month/document metadata separately; do not infer the report month from approval dates or the report-run timestamp. Currency, finality, individual submission dates and operation remain unknown. No cost columns are summed, identifiers deduplicated or crosswalks invented.

Nine synthetic row regression methods cover these cases, schema drift, row limits and full-input validation before truncation. Separate current November/October public workbook checks retain fetch times, hashes, raw cells and row results. This establishes compatibility with two observed files, not every ERCOT workbook. Existing container/XML protections run before row decoding. No dependency, network fetch, MCP tool or access-gate change was added.

Date references reviewed 2026-12-21:

- https://support.microsoft.com/en-us/excel/date-systems-in-excel
- https://learn.microsoft.com/en-us/troubleshoot/microsoft-365-apps/excel/wrongly-assumes-1900-is-leap-year

ERCOT remains the data publisher; code licensing grants no additional upstream data rights. Existing Public audience/classification and public-document gates remain prerequisites for any future network adapter.

## Implemented public MCP adapter

`get_transmission_interconnection_costs` reuses public file discovery for type 27292 and requires Public audience/classification before network access. Documents must pass SecurityStatus P, matching report type, ASCII numeric ID and XLSX extension gates. An explicit ID must be in the recent public listing. No arbitrary URL or authenticated report access is accepted. The observed FriendlyName month/year pattern supplies the reporting month; an unknown pattern fails rather than guessing from approval/publication/run dates. Strict MCP input types reject boolean/floating limits before normalization.

Download checks use the actual byte stream, including missing or misleading length headers, and check the 2 MB cap before appending each chunk. Redirects, HTTP failures, schema drift and invalid later rows return explicit errors without stale/sample substitutions. Payloads preserve catalog and download times separately, hashes, publication/document metadata, exact numeric costs, raw cell/format provenance and explicit unknown currency/finality/measurement time.

Six offline adapter regression methods cover gates, input types, month schema, HTTP errors and exact/overflow stream bounds. Actual stdio initialize/discovery/status/error checks cover all twelve tools, including boolean-limit rejection. `tests/live_cost_smoke.py` separately exercises a real bounded upstream MCP call; its evidence must retain the actual run's timestamps rather than imply continuing live validation.

Next action: verify the next official cost workbook against this strict observed profile and report explicit schema changes; preserve prior source evidence and unknown cost finality. Authenticated report/token checks remain a separate gap until authorized credentials are available.
