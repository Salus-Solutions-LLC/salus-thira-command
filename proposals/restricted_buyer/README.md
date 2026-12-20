# Restricted Protected Member sign-in check

**Proposal for review only.** The application does not load this folder. The callback changes are an unapplied patch. This review does not change a route, sign-in option, release, environment or account.

## What the check would prove

Could the already verified fictional buyer return through the existing Microsoft External ID sign-in and match the one assigned draft and its stored sandbox receipt? A successful return would display one fixed confirmation. The page contains no identifiers, customer text, actual receipt, links, script, form, upload, report or session token. It does not open the workspace.

The ordinary buyer flow can create accounts and sessions. Some workspace reads also update records. Neither path is appropriate for this test. The proposed branch returns before account binding or session creation. There is no impersonation, role change or permission to place an order, pay, submit, upload, issue a report or acknowledge delivery.

## How access would be bounded

1. Use only the development application with secure cookies, PostgreSQL and the reviewed provider configuration. Refuse requests with a SalCAPA staff or member session. Keep ordinary buyer sign-in, pilot settings, automatic provisioning, order drafts, checkout, public sale, intake and uploads off. Unrelated staff handlers stay intact.
2. One separately protected server setting would specify an absolute UTC interval of at most 15 minutes and the reviewed fictional identity, tenant, order, assignment and source. A missing setting leaves existing behavior unchanged. An empty, malformed, premature, changed or expired profile cannot grant inspection access. A request cannot choose any of these values.
3. Begin only on the existing customer route. Preserve the existing authorization code flow, PKCE, signature, issuer, audience, nonce, tenant and email one-time passcode checks. Require a token issued within the window and the exact signed object, provider subject and contact. The contact alone never authorizes a read.
4. Limit the state cookie and database expiry to the earlier deadline. Bind temporary state to this profile and consume it atomically even when verification fails. An ordinary callback cannot consume inspection state or vice versa. Abandoned states expire and only expired inspection rows are removed on the next inspection start. The final cleanup must be verified separately.
5. On a fresh read-only transaction, require the active Client Executive, active tenant and unmodified draft assignment. Verify the existing acceptance, quote, agreement, sandbox payment, absence of a payment hold, source and receipt bytes. Refuse any issued packet for the order or assessment. Recheck time and configuration before the result. Return a non-cacheable page with no ongoing SalCAPA access. Authentication state and routine security events are the only intended local writes. Existing provider and infrastructure logs still apply.

## Test evidence

The two review suites use fictional records in memory. They reconstruct the patch without editing the checkout, compile the complete candidate, and run selected handlers with a simulated identity provider, storage and clock. They exercise successful matching, replay, profile removal and replacement, a second identity, staff isolation, expiry, revoked assignments, wrong scope, payment holds, non-sandbox sessions, changed receipts and issued reports. They test the required PostgreSQL transaction statement with a recording double. The database checks use SQLite in query-only mode. No Microsoft sign-in, PostgreSQL transaction, live storage read or account change was performed by these tests.

Run from the repository root in a clean checkout.

```sh
git apply --check proposals/restricted_buyer/callback.patch
python -I -B -S -m unittest discover -s tests -p 'test_restricted_buyer*.py'
```

The existing package PostgreSQL job also collects two tests through `tests/test_package_quote_workflow.py`. They require the disposable GitHub Actions PostgreSQL 16 service. Each test creates and removes its own randomly named schema using only the synthetic fixture. The first checks the isolation level and attempts a harmless update inside the inspection transaction. PostgreSQL must reject it. The second holds the authorization state until two callbacks are waiting, then requires one confirmation and one denial. A subsequent replay must fail. One exchange, one receipt read and one verification event must occur. The ordinary state and all business rows must be unchanged. Take a pass from the dedicated package job only when all three tests in that file actually ran. The ordinary Linux and Windows runs skip the two database cases.

## Microsoft registration check

Historical configuration describes a combined sign-up and sign-in flow. Its name and a successful login cannot establish the current registration policy. Use an existing authorized read-only session in the external directory. Use the [Microsoft Graph application filter](https://learn.microsoft.com/en-us/graph/api/identitycontainer-list-authenticationeventsflows?view=graph-rest-1.0) for the exact governed buyer client. Verify a single matching flow and its application association. Read [the flow](https://learn.microsoft.com/en-us/graph/api/authenticationeventsflow-get?view=graph-rest-1.0) using existing access. Require the Boolean value `false` for `onInteractiveAuthFlowStart.isSignUpAllowed` as described in [Microsoft's registration guidance](https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-disable-sign-up-user-flow).

Stop if the directory, association, permissions or response are uncertain, the property is absent, or registration is enabled. No consent grant or policy change is part of this check. Record the time and outcome privately. Never include the provider response in the review.

## Remaining gates

Before any integration or activation, obtain approval for the exact tested change. Reconcile the patch with the then-current source. Verify PostgreSQL read-only enforcement and simultaneous callback handling using disposable fixtures. Confirm that the provider permits only existing sign-in for this exercise and cannot enroll a new user. Independently validate the approved fictional account and every private profile value against the protected source. Sandbox payment alone cannot establish that a record is fictional. Keep profile values, codes, receipts and screenshots out of this repository. If any prerequisite cannot be verified, leave the test closed.

Any future image, deployment and timed activation require their own governed evidence and approvals. Preserve the compatible Flywheel reader and settings. Verify the staff baseline, existing closed customer paths and recovery on the same image before testing. Stop on any discrepancy. At expiry or early stop, remove only the temporary setting, check that new and in-flight inspection attempts fail, clear expired inspection state under the approved procedure and confirm unchanged staff access and business records. Never enable general customer sign-in to recover.

**Acceptance still outstanding.** An isolated identity match cannot verify native Protected Member navigation, messages, decisions, responsive layout, staff-link exclusion, report delivery or acknowledgment. Those checks require an authorized assigned member session. Report checks also require a separately reviewed and legitimately issued fictional report.
