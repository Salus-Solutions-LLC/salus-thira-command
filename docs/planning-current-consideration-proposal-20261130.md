# Current planning source consideration proposal

The recovered metadata establishes that all 23,813 current physical files are represented in 23,834 unique source records. The latest four retained search receipts were created on 28 November and cover 23,812 physical files and 23,833 representations. Those receipts do not establish consideration of the current boundary. This proposal refreshes four fixed, generic planning searches under SAL-D125 and SAL-D133.

## Exact proposed operation

After separate exact-revision approval and all required checks, permit one protected development job start. Use the existing execution image, identity, source root and development environment. Create at most four audit receipt rows in the existing consideration-receipt table. Each row belongs to one fixed query and a new task actor. Read back the four rows, reconcile the complete current represented boundary and physical source versions, and verify that the original hold/pause/checkpoint projection is unchanged before and after the search. Export only aggregate counts, query hashes, receipt identifiers and exact run/commit identifiers to the job log.

The existing query service and source-census, membership and receipt verification functions remain unchanged. An isolated function namespace selects the new actor and replaces the service's lazy table-creation helper with a check of the existing receipt columns. No schema creation is permitted. The audit connection derives exact allowed read plans from the frozen service without a database, accepts only the fixed query parameters and bounded result limits, and permits only the exact receipt INSERT. It consumes an insert attempt before the server call; an uncertain result cannot authorize another insert attempt. A duplicate task receipt blocks blind replay, including a prior partial run.

The original control reader stays in a server-enforced read-only transaction with its 15-second statement limit. Its PostgreSQL-equivalent optimized projection is unchanged. Consideration statements receive a separate 45-second connection limit. These search statements previously had no timeout imposed by this helper; this is not a relaxation of the control-reader timeout. The isolated job remains limited to 0.25 CPU, 0.5 GiB, 900 seconds, one replica, no replica retry, one start and no workflow rerun. The internal operation deadline is 780 seconds. Existing bounded read-only Graph retries remain; no receipt write is retried.

## Required checks and cleanup

The proposed workflow requires local scope and failure tests, disposable PostgreSQL 16 tests of both control equivalence and the actual four-receipt service, shell parsing, guarded source binding and Azure template validation. Native PostgreSQL and Azure template checks are mandatory in CI; a local skip does not satisfy them. Only a checked exact revision may be merged. Before starting, verify the isolated job namespace is empty and both existing application/worker images match the pinned runtime. Afterwards, compare their complete configuration projections, remove only the job with this operation/task/run/image identity, and verify absence. Missing readback or changed controls fails the run.

No source status, hold, pause, checkpoint, retry, assignment, access, classification, processing setting or application/worker configuration may be changed. No source bodies, candidate search results, private metadata, keys or new encrypted file are exported. The prior successful encrypted snapshot remains retained. No reader, ingestion recovery, operational adoption, customer release, sending or Charter promotion is authorized.

## Limits and next decision

Actual live duration, memory use and cost remain unknown. Complete represented-boundary consideration is a search/accounting result; it does not establish complete original-content review, source rights, human qualification, material applicability, full research capture or closure of all six remaining assurance gates. Oversized, unavailable, changed or unqualified evidence stays open. Preserve the original work clock and the client draft hold.

This proposal is local and unexecuted until exact publication, checked merge and one-attempt/four-audit-write approval. Earlier zero-write recovery approvals are consumed and do not authorize this operation.
