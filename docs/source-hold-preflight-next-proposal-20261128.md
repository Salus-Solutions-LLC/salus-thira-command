# Proposed correction to the read-only diagnostic

28 November 2026. Local candidate. Exact publication, merge and a new single diagnostic execution need owner approval.

PR #1334 passed all required checks and merged as 0e603bb1303ea775047824a554bc3cf35e0d2d3c. Its protected attempt 46219053975 failed at Azure login with AADSTS700213: the environment-specific identity claim has no matching existing trust record. The six prerequisite reads never started. The diagnostic incorrectly placed the protected environment on the Azure login job rather than using the existing split-job pattern.

This candidate restores the established pattern: a separate protected approval job has no Azure login or token permission. Only after it succeeds does the dependent read job sign in through the existing governed-branch trust. Do not add a federated credential, broaden access or remove the approval dependency. All six fixed read commands and their safe stage/error filtering remain the unchanged existing implementation.

A new activation and wrapper bind the new workflow/tests plus the unchanged earlier implementation and activations. Canonical LF hashes allow only CRLF checkout conversion. Neither failed attempt is replayed. The new read budget remains 240 seconds, each read command at most 35 seconds, with no application-level retries. Both the approval job and the read job have five-minute limits. Actual cost remains unknown.

No resource writes, database or Graph access, encrypted export, deployment, job creation/start, permission change or source snapshot is included. The result can identify a current unavailable prerequisite; it cannot establish why an earlier unretained request failed or close source qualification and the seven broader assurance gates. Further correction or a new snapshot requires its own concrete scope and authority. Keep the conditional Charter revision unchanged and unpromoted until its gates pass; keep the engagement plan as a draft pending local approvals and field checks, with no reader activation or sending.
