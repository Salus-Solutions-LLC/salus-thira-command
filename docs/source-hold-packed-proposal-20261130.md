# Lossless packing of the bounded private metadata snapshot

PR #1343 passed all 30 checks, including real PostgreSQL 16 equivalence, and merged as edf1b69994f9071a7dcbadf6992786ca2b225b20. Its one approved run, 46520508609, passed both database observations but stopped at ENCRYPTED_TRANSPORT_BOUND before any file creation. Existing application and worker configurations matched; the owned temporary job was removed. The attempt is consumed.

## Concrete change

Add a reversible codec before the existing encryption function. Repeated strings and identical containers are stored once and referenced by index. Compress that representation with bounded BZip2 and encode it for the unchanged original encryption function. Keep every value, field, array position and both observations, including changed records and false comparison results. Store the original canonical byte count and SHA-256 and the packed representation's identity. Before encryption, decode the pooled value and verify exact canonical identity. The restricted operator uses the matching new bounded decoder after the original authenticated decryption function; do not treat the packed representation as a source record itself.

Keep the original 48 MiB plaintext limit and 3,200,000-byte encrypted-file limit. Bound recursive depth, node count and expanded JSON bytes; reject bad indices, forward/cyclic references, duplicate dictionary keys, unknown formats, changed digests and binding drift. This does not guarantee live data will fit. High-entropy fictional data can still exceed the limit and must fail without truncation or a larger limit. Initial local string-only and container-pool attempts did not fit the high-entropy case; preserve that result rather than calling it a successful live fix.

## Unchanged controls

Preserve all six predecessor modules byte for byte, the proved CONTROL_00 rewrite, all fixed SQL and parameters, server read-only/rollback, 15-second statements, row limits, existing access and recipient, 0.25 CPU, 0.5 GiB, 900-second execution, 780-second observation, 30-minute workflow, one start, zero replica retries and at most one encrypted metadata file. No database writes or new audit receipts, source bodies, record deletion, source processing, role/trust/network change, application/worker deployment, qualification, reader activation or sending. Verify actual private permissions, encrypted bytes/readback, local recipient recovery, current source/hold comparison and exact owned-job cleanup. Actual cost, live size and live memory use are unknown.

## Checks and approval

Require codec edge/negative tests, complete actual bootstrap/source checks, native PostgreSQL 16 equivalence, Linux shell parsing, Azure template compilation and all exact-head checks before merge. Use a fresh activation; never replay a consumed workflow. Separate exact publication, checked-merge and one-attempt authority is required. All seven assurance gates still govern Charter promotion. The member-neutral local Charter reconciliation preserves the approved policy bytes but remains unpublished and unpromoted. Compass stays an unchanged draft pending local approvals and field checks.
