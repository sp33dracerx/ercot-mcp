# Proposed cache admission budget

This review change limits retained result graphs using an estimated 64 MiB byte
budget alongside the existing 32-entry, 60-second cache. It changes retention,
not source data, download limits, authentication, response schema or error rules.
A valid response larger than the budget is returned with cached=false and is not
retained. Oldest admissions are evicted until a new eligible response fits.
Expired entries are discarded before replacement; errors do not become stale
successes. Both initial results and cache hits remain isolated from cached facts.

## Evidence and alternatives

The public engineering checkpoint at commit
a4e409f6aa58a916812b75c9bcd256e27b7fe2d4 records eleven official dashboard
captures totaling about 5.8 MiB of estimated cache storage. An offline replay of
32 copies of the largest captured feed reached about 65.2 MiB. This was a
simulation, not an observed production failure. Source SHA-256 values and
retrieval times are in that checkpoint. The official feed used for the largest
case was https://www.ercot.com/api/1/services/read/dashboards/generation-outages.json.

| Option | Tradeoff |
| --- | --- |
| Keep only the 32-entry limit | Simple; parsed payload size varies widely |
| Count wire or serialized JSON bytes | Cheap/deterministic; misses parsed object expansion |
| Estimate retained Python result graphs | Accounts for parsed containers; runtime-dependent, adds traversal cost |
| External cache/allocator dependency | Additional maintenance and installation burden |

The proposal uses sys.getsizeof and identity deduplication per result, with no
new dependency. Shared objects across entries may be counted more than once,
which is conservative. The 64 MiB policy is a review choice calibrated against
the observed simulation, not an ERCOT specification or measured process ceiling.
Consult https://docs.python.org/3.12/library/sys.html#sys.getsizeof for its limits.

## Acceptance and limits

Tests cover byte-budget eviction before the entry cap, exact admission boundaries,
expired replacement accounting, oversized response bypass, repeated entry
evictions, source-result preservation and upstream failures. Existing timestamp,
forecast, credential and public-classification tests must continue to pass.
Actual MCP protocol and bounded public price/feed reads are separate live checks.

The accounting excludes cache-key and dictionary-index bookkeeping, transient
parsed responses, traversal bookkeeping, returned/deep-copy objects and allocator
or process overhead. It is not a process RSS/CPU limit or an XML/JSON sandbox.
The shared result traversal adds CPU cost per uncached response. Review the
policy and observed measurements before merging; authenticated report payloads
remain unverified without authorized credentials.

ERCOT remains the source publisher; code licensing grants no additional rights
to upstream data. No credentials, private reports, new accounts or paid services
are required by this change.
