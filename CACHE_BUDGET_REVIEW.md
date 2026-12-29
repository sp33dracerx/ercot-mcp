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

## Indicative offline timing, 2026-12-15

Measured against main revision `7abbf268cc2a7e946e1aa38e2df7a005700c04f7` and proposal
revision `0f1d195d7088381de93628c018a644e286b05fd1`, using Python 3.12.16.
Five samples per condition followed warmup, with baseline/proposal order
alternated. Only the fetch call was timed; source equality assertions ran outside
the timing. HTTP transport replay was offline and made no upstream requests.

| Condition | Main median (ms) | Proposal median (ms) |
| --- | ---: | ---: |
| Uncached admission | 25.512 | 37.566 |
| Cached response | 13.280 | 13.301 |

Uncached ranges were 24.491-72.985 ms for main and 30.886-131.206 ms for the proposal.
The observed extra median admission cost was 12.054 ms. This is a small, noisy
single-host sample, not a production latency guarantee or acceptance threshold.
It excludes live network delay, process RSS and authenticated report shapes.
The result does not authorize merging the policy.

The replay used 488075 bytes from the official outage dashboard linked
above, raw SHA-256 `141d7846b7f3464bb0e4d4c4d0910f1cea4071d0d6197a820233336e6905db02`.
Exact source JSON and cached/uncached flags were preserved in every sample.
