# Release branch policy

## Routine software releases [SALUS-RELEASE-001]

Marc grants standing authorization for routine Salus software releases within approved scope. Proceed without asking Marc to review or approve individual revisions, pull requests, merges, freezes, builds, deployments or verified rollback. This includes the current SalCAPA™ release. This decision supersedes earlier requirements for Marc's separate sign-off on those steps. It does not grant anyone administrative rights.

Escalate to Marc only for a security decision or a spending decision. Stop the affected action if it creates unapproved exposure, changes access or security controls, requires risk acceptance, incurs a new financial commitment, or cannot be bounded within the approved daily and monthly limits. Fix ordinary failures and recheck independently. Never treat missing cost data as zero. Honor stricter task limits, explicit holds, single-run constraints and any later instructions. Keep member decisions, report issue, confidential disclosures and other non-release decisions under their own authority.

Before promotion, verify scope, public disclosure safety, current owner, exact source and target revisions, required reviews and passing checks, recovery evidence, rollback target and spending allowance. Stop on drift or missing evidence, resolve the cause and revalidate. Preserve branch protections and immutable releases. Verify merge ancestry, image digest, serving version, affected workflows and isolation after release. Record the evidence, exceptions and lessons in the existing task and handoff. Never retry a protected action on an uncertain outcome.

Stable tested baselines are preserved as immutable-by-practice `release/vX.Y` branches before further development continues on `main`. Existing release branches should not be force-updated during normal development.
