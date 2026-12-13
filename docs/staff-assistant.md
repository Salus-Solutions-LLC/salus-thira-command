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
