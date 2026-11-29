# Proposed query tracing and one bounded recovery attempt

29 November 2026. This local candidate requires approval of its exact revision for public publication, checked merge and one new protected attempt.

PR #1339 passed all 31 checks and merged as `3cce9b88001269a882b92a7d468383b0569dc0a6`. Its approved run, `46320053911`, created and started the job but failed. Both existing component configurations matched afterward, and removal of the owned job was verified. No encrypted file was retained. That attempt is consumed.

The separately approved Azure log review found `QueryCanceled` at 22:56:10.583 UTC, 15.309 seconds after the second database observation began. This is consistent with the reader's 15-second statement limit. The exact canceled query and cancellation reason remain unknown. The observed container exit was `ProcessExited`, code 1. The first log query found no usable legacy tables; the corrected query used the observed resource-specific tables with the same job, time and 100-row limit.

Add one tracing module around the unchanged frozen reader. It sends the same fixed SQL and parameters under the same server-enforced read-only transaction, rollback and 15-second statement limit. It adds no SQL, writes, retries or source bodies. Fixed query labels identify the query being executed or fetched. Allowlisted SQLSTATE codes and an exact comparison with the known server timeout message distinguish statement timeout from other cancellation. Query text, parameters, rows, credentials and raw errors are never printed. Unknown causes stay unknown. The new activation, run, commit and source hashes bind the added module; all consumed controllers, activations, modules and templates remain unchanged.

This provides diagnostic evidence for a new attempt. It is not a proved performance fix, and success would not identify the old canceled query retrospectively. A further failure must remain explicit. No timeout increase, index or schema change, permission change or automatic retry is included.

The proposed attempt retains the existing scope:

- Two database observations and two fixed-root Graph metadata inventories; zero database writes, new search receipts or source bodies.
- At most one encrypted metadata file in the existing prebound owner-only folder. Require exact byte and owner readback, followed by protected local recovery and decryption with the existing recipient key.
- One temporary job: 0.25 CPU, 0.5 GiB, 900-second execution limit, 780-second observation budget, 15 seconds per SQL statement, one start and zero replica retries. The workflow allows 30 minutes for setup, observation, readback and cleanup. Existing GET-only retries remain bounded; writes and starts are not retried.
- Compare both existing components. Remove only the temporary job matching the exact operation, task, new run and image, then verify absence. Preserve observed drift and independent qualification and capture gates.

Creating the temporary job and scoped deployment record are resource writes. Actual cost is unknown. No access, role, trust, network, existing app or worker deployment, source processing, hold, pause, reader, sending, qualification or operational adoption change is included.

Require all exact-head checks, Linux shell parsing and Azure template compilation before checked merge. Private permissions, retention, readback, control comparison and cleanup remain live gates. All seven assurance gates still govern Charter promotion. The engagement plan remains a draft pending local approvals and field checks.
