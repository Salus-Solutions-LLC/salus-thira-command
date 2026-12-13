# Staff guidance in SalCAPA™

The five Research & Planning areas offer independent questions. Assigned staff use their existing SalCAPA™ session. A question preview shows the general instructions and question. This service cannot open Marc’s chats, search case material, make findings, issue a report or take action.

## Controls

The server resolves an approved pair of codes. Only fixed general text and model settings go to the OpenAI Responses API. The request disables response storage. Provider abuse monitoring may still apply. Check the organization’s approved data controls before activation. Answers appear as plain text and clear on navigation. The audit log records request reservations and outcomes with assignment, user, question code, area and model. It excludes answer text and secrets.

## Activation and rollback

Leave disabled until a separate protected deployment and authorization. Use a dedicated organization project and the existing managed identity to resolve salus-staff-openai-key from Key Vault. Keep SALUS_SECRET_BACKEND set to azure_keyvault and leave the direct SALUS_STAFF_OPENAI_KEY variable unset. Configure SALUS_STAFF_OPENAI_MODEL, SALUS_STAFF_AI_DAILY_REQUESTS (1–9999 per tenant per UTC day) and SALUS_STAFF_ASSISTANT_<tenant_id>_<user_id>=1 for each verified staff assignment holder. Never store real values in source. Enable SALUS_STAFF_ASSISTANT_ENABLED=1 last. The daily request ceiling counts provider failures too. It does not cap dollar cost. Review provider pricing and agree a budget first.

Verify exclusion of anonymous users, Protected Members, report-only sessions and unassigned staff. Check one authorized request only after paid use is approved. Confirm denial on assignment withdrawal. Disable the global flag to stop new requests and hide the panel on reload. Revert to the prior verified image if needed. Existing dashboard links are independent.

## Private dashboard links

The private links are independent of assistant activation. Confirm the authenticated staff tenant, active user and assignment first. With managed Azure secrets, use salus-staff-chat-<tenant>-<user>-<area> for each lowercase area (rollout, osint, library, advon). Store only the verified destination UUID. Never use a shared Web Links row for a private conversation. Do not set a direct value or name override for a managed route. Enable SALUS_STAFF_CHAT_VAULT_ENABLED=1 only after verifying those references. A missing or malformed entry omits that link. Remove the managed entries or switch off vault routing with no direct overrides to disable. Confirm no link is available to another account, a revoked assignment or the review queue.

## Offline verification

Run python -m unittest discover -s tests -p test_staff_assistant.py with the repository dependencies. The provider is mocked.

## Optional internal assignment

An explicitly assigned Salus staff member may choose **Salus internal work** under Research & Planning before there is a customer assessment. This area offers five written guides with 25 entries. It does not list assessments or provide customer data, searches, operations records, report access or issue controls. Review queue has no chat. Private conversations still require the intended account. The guide works with paid guidance and private routing switched off.

Keep internal work disabled until separate approval of the staff scope and deployment. Verify the staff tenant, user, role, clearance and Microsoft identity through a protected review. Only an active System Administrator or Assessment Director in an active tenant can qualify. Use the exact Entra staff sign-in recorded by the server. A buyer session, an email match, a role by itself or a past session cannot qualify.

1. For each approved staff assignment, set `SALUS_STAFF_INTERNAL_<tenant_id>_<user_id>` to the lowercase SHA-256 of the ASCII string `salus-internal-v1|<tenant_id>|<user_id>|<issuer_hash>|<subject_hash>`. Use positive decimal IDs without leading zeros and the two lowercase hashes of the approved sign-in from the identity acceptance record. Keep this binding and all live IDs outside source and shared logs. Never assign a customer assessment to turn this on.
2. Set `SALUS_STAFF_INTERNAL_ENABLED=1` after checking the individual binding. Confirm the five areas are visible and access to customer records is unchanged. An absent or ambiguous sign-in record denies access. Each area change rechecks the current session and assignment.
3. If separately authorized, follow the managed private routing steps above for that staff account. Include ADVON only after its planning assignment and need to know have been confirmed. Keep credentials and conversations private. Check all intended links and confirm an account outside the assignment cannot see them.
4. Paid guidance additionally requires the approved managed project, model, budget and original per-user and global settings, plus `SALUS_STAFF_INTERNAL_AI_<tenant_id>_<user_id>=1`. The same daily tenant quota covers internal and assessment requests. The paid endpoint accepts exactly one scope. Internal calls use `internal: true` and omit all assessment data. No assessment-based authority is conferred by either internal switch.
5. To withdraw access, remove the approved binding and the internal AI flag or disable internal work globally. Refresh and verify denial. Revoke private routing independently if needed. Never change an assessment mapping to repair an internal assignment.

Run `python -m unittest discover -s tests -p test_staff_internal.py` with Node available to include the dashboard harness. Use synthetic assignments only in tests.
