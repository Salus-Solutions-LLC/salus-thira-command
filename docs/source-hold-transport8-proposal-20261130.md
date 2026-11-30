# Proposed encrypted file limit: 8,000,000 bytes

## Proved problem

PR #1345 exact3ea passed all30 checks and merged as df001c19b1ce47fa4796d1ce9d3159343f592671. Approved run46525377741 attempt1 collected both database observations but again failed ENCRYPTED_TRANSPORT_BOUND before file creation. Both runtime projections matched and owned-job removal passed; destination empty and no key opened. The attempt is consumed. Lossless packing worked on fictional data but did not fit the live snapshot inside3,200,000bytes. The exact live encrypted size was not emitted.

## Explicit proposed change

Raise only the encrypted file cap from3,200,000 to8,000,000bytes. Keep the same complete metadata projection, source set, all observations, existing receipts, original48MiB plaintext cap, pooled/BZip2 representation, recipient and authenticated encryption. No source body or additional field is added. This changes a prior guard and requires explicit new exact approval; do not infer it from earlier unchanged-limit approvals. Actual live fit is unproved.

An isolated function namespace uses the frozen original crypto, retention and local-open code with the newly approved byte cap; original modules/globals remain unchanged. Calculate the same complete encrypted value the original function already builds before its guard, emit only its byte count and the approved limit, then enforce8,000,000 before any return or retention. The temporary calculation ceiling is twice the unchanged plaintext cap to allow size reporting; it grants no larger file or input scope. If still too large, stop with actual size evidence rather than truncate, increase limits or retry. No filename,source identifier,raw error,content or key is printed. The new console verifier enforces8,000,000 and every existing completion/owner/digest/drift check. False comparisons remain evidence,not acceptance.

## Unchanged scope

At most one encrypted metadata file in the existing bound owner-only folder; no replacement or database writes/new receipts. Same fixed SQL and parameters, server read-only/rollback,15-second statements,150000row bounds,existing access,0.25CPU,0.5GiB,900-second execution,780-second observation,30-minute workflow,one start and zero replica retries. Same recipient and required permission,byte readback,restricted local recovery,current source/hold comparison and exact owned-job cleanup. No role/trust/network change,app/worker deployment,source processing,qualification,reader activation,sending or Compass change. Actual cost and live memory/size remain unknown. The larger ciphertext can contain more encoded bytes; it does not expand the already approved logical metadata or plaintext scope.

## Review and authority

Require frozen-function/global isolation,real encryption/decryption above the old cap,oversize rejection,safe numeric-output,console negatives,actual eight-module bootstrap,all recovery tests,native PostgreSQL16 comparison,Linux shell,Azure template and every exact-head check before merge. All seven assurance gates still govern Charter promotion. The current local policy reconciliation preserves original policy and latest checklist changes but remains unpublished/unpromoted; its eventual exact promotion authority is separate. Compass stays draft pending local approvals and field checks.
