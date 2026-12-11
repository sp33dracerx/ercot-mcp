# Changelog

## 0.3.0 - 2026-12-11

- Add bounded public NP6-905-CD settlement-price CSV/ZIP retrieval.
- Validate public catalog membership, file/schema/row limits and provenance.
- Preserve source delivery fields and negative price strings without conversion.
- Add parser and access-boundary tests; MCP interface now exposes ten tools.

## 0.2.0 - 2026-12-08

- BIG DAWG PACK, with 425 public-audience EMIL metadata entries.
- Eleven working dashboard feeds and a saved verification ledger; failed locational-map feed excluded.
- Four new MCP tools for catalog search, dashboard discovery/retrieval and public file discovery.
- OSINT source map, refresh script and five additional tests.

## 0.1.0 - 2026-12-08

- Initial MIT-licensed source release.
- MCP tools for supply/demand, fuel mix, catalog discovery, report queries and configuration status.
- Stdio and localhost Streamable HTTP transports.
- Provenance, short-lived bounded cache, response limit and explicit errors.
- Seven automated tests plus a real MCP stdio protocol smoke test.
- Both dashboard feeds returned HTTP 200 during initial development verification.
- Authenticated ERCOT report requests remain unverified without credentials.
