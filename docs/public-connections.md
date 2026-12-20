# Public connections in SalCAPA™

## Development review • 19 December 2026

Administration → Public connections is restricted to signed-in System Administrators with Highly Sensitive clearance. Only the authorized tenant and explicitly enabled sources can make requests. The screen shows the last attempt, last successful snapshot, first item date when available, count, up to 20 unvetted examples and 10 recent outcomes. Refresh status reads stored results. Check now requests one due source. Pause prevents later checks and rejects late saves. A request already sent may finish at the publisher.

### What the pilot covers

| Discipline | Public source | Observed records | Coverage limit |
| --- | --- | ---: | --- |
| Geopolitical intelligence | [UK FCDO](https://www.gov.uk/foreign-travel-advice.atom) | 20 | Country advice changes only |
| Travel intelligence | [FAA](https://nasstatus.faa.gov/api/airport-status-information) | 7 | Airport status, separate from NOTAMs |
| Infrastructure resilience | [Missouri](https://traveler.modot.org/timconfig/feed/desktop/mo_wzdx.json) and [Minnesota](https://mn.carsprogram.org/carsapi_v1/api/wzdx) | 350 and 56 | Work zones may be planned. Missing impacts stay unknown. |
| Infrastructure resilience | [TfL roads](https://api.tfl.gov.uk/Road) and [Tube](https://api.tfl.gov.uk/Line/Mode/tube/Status) | 24 and 11 | London only. Powered by TfL Open Data. |
| Environmental intelligence | [USGS](https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson) | 5 | Rolling one-hour earthquake window |
| Emergency management | [GDACS](https://www.gdacs.org/xml/rss.xml) | 287 | Global disaster bulletins. Confirm with local authorities. |
| Food and water security | [FDA](https://api.fda.gov/food/enforcement.json?sort=report_date:desc&limit=25) | 25 | Latest food enforcement sample. Missing recall numbers retain an event-based reference. |
| Food and water security | [Newfoundland and Labrador](https://maps.gov.nl.ca/water/mapservices.htm) | 208 | Check issue dates and confirm rescissions with the utility. |
| Weather and climate | [NHC Atlantic](https://www.nhc.noaa.gov/index-at.xml) | 1 | Atlantic bulletin index only |

These are separate anonymous development observations on 19 December, not production or historical coverage. Counts change. Retrieval age and item age are independent. Neither an empty response nor a missing record establishes safety. Current gaps include local emergency orders, U.S. water systems, wider road and rail networks, power interruptions, NWS warnings, shelters, fire imagery and conflict-specific reporting. No protected locations, arbitrary URLs, keys, paid accounts, third-party scripts or browser sessions enter the collector.

### Operational boundary

1. Reconcile the deployed image, external job inventory and redacted service records before enabling a source. Record publisher terms, permitted reuse, cadence, cost, retention, owner, approval and fallback. Keyless access does not guarantee unrestricted reuse. Retain the separate Knowledge & Discovery pause.
2. The feature defaults off. Deployment administrators control one positive tenant ID in `SALUS_FEED_TENANT` and a comma-separated list of exact keys in `SALUS_PUBLIC_FEEDS`. See [the catalog](../priority_feeds.py) for fixed HTTPS paths and minimum intervals. Never accept URLs from a user. After separate authorization, a single periodic job can invoke `python salcapa_feeds.py` with `SALUS_FEED_WORKER=1` and the same configuration. The application template creates no scheduler. The separately approved job below controls collection. Allow time for the GDACS one-minute publisher interval. Confirm gateway timeouts before enabling manual checks.
3. The application uses its existing database and audit log. The first authorized dashboard load initializes the tenant-keyed state table. Verify PostgreSQL permissions, concurrent runs, restore and retention in staging before promotion. A stale revision cannot replace a newer result. Interrupted attempts become retryable after the minimum interval. Two missed intervals mark old retrievals overdue. Failures retain the previous successful sample. Review failed and interrupted sources against publisher notices.
4. Records remain candidates. The administrator-only COP panel shows up to three examples per recently retrieved source. It withholds reports from failed, disabled, paused, stale or interrupted sources. Refresh snapshot reads the service record. It cannot collect from publishers, qualify evidence, create a finding, change risk or issue alerts. Require a separate reviewed workflow with issuer verification, cancellation, expiry, false-positive and access-isolation tests before inclusion in any operational decision or alert. Verify the live signed-in release, job receipts and both screen sizes after authorized deployment.
5. For rollback, pause sources, stop the approved worker and remove the source allowlist. Preserve history and audit records. Restore only a compatible approved release. No production configuration is changed by this review.

### Repeatable checks

Run `python -m unittest discover -s tests -p test_public_feeds.py`, `node tests/test_role_home.cjs` and `node tests/test_public_feeds_ui.cjs` from the repository root with the pinned Python dependencies. The last test requires Playwright and Edge. Set PYTHON to the interpreter if necessary. Set PREVIEW_DIR only for local simulated previews. The browser fixture blocks outside requests and uses no staff session.

The first checks exposed a GDACS request-rate directive, an FDA item without a recall number and missing Minnesota impact fields. Preserve those cases in regression testing. Do not treat publisher access failures as empty results.

### Release verification

The v3.307 template defaults to zero and an empty list. The approved deployment must bind the internal Salus application tenant to `publicFeedTenant` and the selected keys to `publicFeedKeys` using protected configuration. Never infer that tenant from a default, customer account, URL, identity directory or test fixture. The existing knowledge worker is separate. This template does not schedule collection or change its identity.

Verify the dashboard in a fresh administrator session on the accepted release. Confirm that another tenant and Protected Member views cannot see the results. For each authorized key, match the server attempt, receipt, count, latest sample and source attribution to the signed-in dashboard and COP snapshot. Check the failure and expiry behavior using synthetic data outside production. Do not report successful polling from a configuration flag. The UI is a dated snapshot. It does not stream changes or refresh an already open page in the background.

### Scheduled collection for the Azure development workspace

The v3.307 schedule uses a single Azure Container Apps job with the verified application image, existing managed identity and internal tenant. One replica checks eligibility every five minutes UTC. Each execution is limited to 260 seconds with no automatic retries. Public access is keyless. Azure compute, logs and database use can incur charges.

| Minimum interval | Sources |
| --- | --- |
| 10 minutes | FAA, TfL Underground, USGS |
| 15 minutes | TfL roads |
| 30 minutes | Missouri, Minnesota, GDACS, NHC |
| 60 minutes | Newfoundland and Labrador, FCDO |
| 360 minutes | FDA |

Intervals run from the last attempt. The next eligible timer can be later than the minimum. A paused source stays paused. A failed check retains the prior sample and the COP withholds stale or failed results. Check recent outcomes against the scheduled execution time. Use Refresh status and Refresh snapshot to read stored results without triggering collection. An open page requires a refresh to show changes.

The workflow waits for the first successful scheduled execution before setting the application worker permission. The web process does not start a timer. Confirm newer successful retrievals separately from job success. Preserve the existing release, settings and unrelated schedules. On initial failure, verify ownership before removing only the new job and its application permission. Review uncertain outcomes before recovery. After acceptance, use Pause for a source hold. Disabling the job and removing the permission requires a governed change. Preserve history and review publisher rights before reuse.
