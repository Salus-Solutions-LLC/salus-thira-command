# Public connections in SalCAPA™

## Analyst-led disciplines · 21 December 2026

The additional eight connectors automate discovery only. Each card states that analyst review is required in both the administrator dashboard and Common Operating Picture. Use the publisher link to investigate the underlying material. Verify authority, dates, geography, contrary evidence, corrections and local applicability before human qualification. No inference about a Protected Member, scoring, contact, finding, operational alert or automatic action follows from retrieval.

| Discipline | Fixed public source | Isolated sample | Minimum minutes | Review boundary |
| --- | --- | ---: | ---: | --- |
| Protective intelligence | [US protective security references](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bterm%5D=%22protective%20security%22) | 10 | 720 | Analyst review required. Federal Register phrase matches. Verify issuer and date. No threat scoring. |
| Criminal intelligence | [UNODC historical homicide rates](https://api.worldbank.org/v2/country/all/indicator/VC.IHR.PSRC.P5?format=json&mrnev=1&per_page=400) | 244 | 1440 | Analyst review required. World Bank · UNODC · CC BY 4.0. Years vary. No current local risk inference. |
| Diplomatic intelligence | [Foreign, Commonwealth & Development Office (UK)](https://www.gov.uk/government/organisations/foreign-commonwealth-development-office.atom) | 20 | 360 | Analyst review required. Verify mission and host ministry notices independently. GOV.UK · OGL v3.0. |
| Event intelligence | [US Coast Guard special local regulations](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bagencies%5D%5B%5D=coast-guard&conditions%5Bterm%5D=%22special%20local%20regulations%22) | 10 | 360 | Analyst review required. Marine event leads. Check location, timing, changes and cancellation. |
| Media verification | [US deepfake policy references](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bterm%5D=%22deepfake%22) | 10 | 720 | Analyst review required. Federal Register leads. Verify original media independently. No authenticity verdict. |
| Human factors | [US fatigue risk management references](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bterm%5D=%22fatigue%20risk%20management%22) | 10 | 720 | Analyst review required. Check local rules with a specialist. No individual or staffing judgments. |
| Business continuity | [US business continuity references](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bterm%5D=%22business%20continuity%22) | 10 | 720 | Analyst review required. Check dependencies privately. Owner approval required before action. |
| Emerging technology | [NIST artificial intelligence publications](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bagencies%5D%5B%5D=national-institute-of-standards-and-technology&conditions%5Bterm%5D=%22artificial%20intelligence%22) | 10 | 720 | Analyst review required. Verify standard, version and relevance. No alerts or system changes. |

### Reading the samples

- Six [Federal Register](https://www.federalregister.gov/developers/documentation/api/v1) searches each retain the ten most recent document titles, identifiers, types and dates for the fixed phrases “protective security”, “special local regulations” (Coast Guard), “deepfake”, “fatigue risk management”, “business continuity” and “artificial intelligence” (NIST). A match can be in the document body. Check the official edition and amendments. Protective references do not establish a threat. Marine regulations do not establish an event is going ahead. Media policy cannot authenticate an image. Require direct publisher and independent evidence.
- [UNODC via World Bank](https://data.worldbank.org/indicator/VC.IHR.PSRC.P5), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The connector formats the latest nonempty intentional homicide rate per 100,000 for each reporting geography, including regional and income aggregates. The sample spans 1994–2023. The title gives the observation year. The publisher date is the dataset update. Check participation, methodology, local authorities and reporting lag. Do not sum overlapping groups or infer dispatch, risk or individual conduct.
- [Foreign, Commonwealth & Development Office](https://www.gov.uk/government/organisations/foreign-commonwealth-development-office) activity metadata under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Contains public sector information licensed under the Open Government Licence v3.0. Check both host and mission notices. Never send contacts or itineraries in queries.
- The sample is 324 observations and publication leads, including 100 retained examples and up to 24 COP titles. Counts can change or overlap. Other jurisdictions, primary incident records, case work and manual source verification remain outside this automation. A fresh check can retrieve old material.

### Activation boundary

The proposed list in registry order is `mo,mn,water,fcdo,faa,tube,usgs,gdacs,fda,nhc,roads,labor,company,investigate,finance,marine,rail,health,comms,supply,building,reputation,rules,community,flood,history,protect,crime,diplomacy,events,media,fatigue,continuity,technology`. Preserve the existing 26 until the exact release, image and activation are approved. Keep the same five-minute job, one research slot per tick and existing rail priority. Allow extra cycles for previously due feeds. Compare all 34 source histories against the switch time and verify the eligible samples in the signed-in COP at desktop and mobile widths. Do not use manual collection as proof of scheduling. On failure restore the verified previous application, public worker, command and list under the existing ownership checks. Preserve all other schedules, holds, assignments and audit history.


## Priority 2 research connectors · 20 December 2026

These 15 adapters cover one research use in each Priority 2 discipline from the 19 December audit. The original 11 feeds cover seven disciplines. Eight disciplines remain with analysts. The figures below are samples from isolated, keyless requests on 20 December. They do not measure current incidents, unique entities, complete global coverage or scheduled delivery. The same notice can occur in multiple searches.

| Discipline | Fixed public source | Sample | Minimum minutes | Research boundary |
| --- | --- | ---: | ---: | --- |
| Civil unrest and labor disruption | [Central Arbitration Committee (UK)](https://www.gov.uk/government/organisations/central-arbitration-committee.atom) | 20 | 360 | UK labor decisions and updates. Confirm any strike and its timing locally. GOV.UK · OGL v3.0. |
| Corporate intelligence | [Companies House (UK)](https://www.gov.uk/government/organisations/companies-house.atom) | 20 | 360 | Registry updates only. Verify individual filings and amendments separately. GOV.UK · OGL v3.0. |
| Investigative research | [USAspending agency directory](https://api.usaspending.gov/api/v2/references/toptier_agencies/) | 111 | 1440 | US agency codes and fiscal periods for follow-up. No recipient or award matching. |
| Financial intelligence | [OFAC publications](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bagencies%5D%5B%5D=foreign-assets-control-office) | 10 | 360 | US Federal Register notices only. Verify current listings and removals. No identity matches. |
| Maritime intelligence | [US Coast Guard publications](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bagencies%5D%5B%5D=coast-guard) | 10 | 180 | Federal Register updates. Confirm restrictions, dates and cancellations with local authorities. |
| Rail transportation | [TfL Elizabeth line and Overground](https://api.tfl.gov.uk/Line/Mode/elizabeth-line,overground/Status) | 7 | 15 | London line status. Confirm trips and restoration with the operator. Powered by TfL Open Data. |
| Public health intelligence | [UK Health Security Agency (UK)](https://www.gov.uk/government/organisations/uk-health-security-agency.atom) | 20 | 360 | Health publications. Check local health advice and receiving capacity independently. GOV.UK · OGL v3.0. |
| Internet and communications | [FCC publications](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bagencies%5D%5B%5D=federal-communications-commission) | 10 | 360 | US Federal Register updates. Carrier coverage and outages require separate confirmation. |
| Supply chain intelligence | [US supply chain references](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bterm%5D=%22supply%20chain%22) | 10 | 360 | Federal Register phrase search. Verify any actual shipment or port impact. |
| Facility intelligence | [Building Safety Regulator (UK)](https://www.gov.uk/government/organisations/building-safety-regulator.atom) | 20 | 360 | Building safety guidance and news. Verify conditions at each site. GOV.UK · OGL v3.0. |
| Reputation intelligence | [FTC references to deceptive practices](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bagencies%5D%5B%5D=federal-trade-commission&conditions%5Bterm%5D=%22deceptive%22) | 10 | 360 | Federal Register keyword leads only. Verify context and outcome before drawing conclusions. |
| Legal and regulatory intelligence | [US Federal Register rules](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Btype%5D%5B%5D=RULE&fields%5B%5D=title&fields%5B%5D=type&fields%5B%5D=document_number&fields%5B%5D=publication_date&fields%5B%5D=effective_on) | 10 | 360 | Latest rule documents. Check the official edition, amendments and effective dates. |
| Community intelligence | [American Community Survey references](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bagencies%5D%5B%5D=census-bureau&conditions%5Bterm%5D=%22American%20Community%20Survey%22) | 10 | 1440 | US Census Bureau publications in the Federal Register. No neighborhood estimates. |
| Insurance and loss intelligence | [FEMA flood references](https://www.federalregister.gov/api/v1/documents.json?order=newest&per_page=10&conditions%5Bagencies%5D%5B%5D=federal-emergency-management-agency&conditions%5Bterm%5D=%22flood%22) | 10 | 720 | Federal Register flood notices can include proposals. Verify maps separately. No claims totals. |
| Historical incident intelligence | [Rail Accident Investigation Branch (UK)](https://www.gov.uk/government/organisations/rail-accident-investigation-branch.atom) | 20 | 360 | Rail investigation updates. Check report status and corrections. Historical context only. GOV.UK · OGL v3.0. |

### Access and interpretation

- [Federal Register API](https://www.federalregister.gov/developers/documentation/api/v1) supplies up to ten recent documents per filter. Check the document number against the official edition, corrections, effective dates and subsequent withdrawals. A future publication date is flagged. A keyword hit may appear only in the body of a document. The research panel does not establish a violation, sanction, current navigation restriction, outage, insured loss or demographic estimate.
- [GOV.UK reuse](https://www.gov.uk/help/reuse-govuk-content) follows the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Contains public sector information licensed under the Open Government Licence v3.0. Retain attribution and respect third-party exclusions. The date is the activity update date. Confirm preliminary and final reports with the issuing office.
- [USAspending](https://api.usaspending.gov/) supplies department codes and fiscal periods only. Fiscal periods are not retrieval or publication times. Check award recipients separately. Powered by [TfL Open Data](https://tfl.gov.uk/info-for/open-data-users/). Confirm routes, times and service changes before travel. No passenger or facility information is sent.
- Use the existing administrator review panels. A retrieved snapshot can include old information. A changed title, date or detail changes the revision. Review revisions, conflicts and source omissions at the publisher. No automated subject matching, targeting, risk changes, mapping or operational alerts. Retain the existing restrictions on access, untrusted input, retries, manual checks and failed snapshots.

### Controlled activation and recovery

Keep the current approved list until a separate reviewed image and deployment authorize both the application and the single scheduled worker. Candidate list in registry order:

`mo,mn,water,fcdo,faa,tube,usgs,gdacs,fda,nhc,roads,labor,company,investigate,finance,marine,rail,health,comms,supply,building,reputation,rules,community,flood,history`

The worker keeps the original checks first and admits at most one additional research source per five-minute run. Rail has priority when due, then the least recently attempted source. At five-minute intervals the first pass can take about 105 minutes, longer after delays or failed checks. No second job, new credential or paid data service. Existing Azure compute and logs may incur charges.

Before release, compare both components with their frozen sources, verify the active assignment, four schedules, limits, access boundaries and immutable rollback images. After deployment, compare scheduled receipts with the prior baseline without manual collection. Verify all 26 success times and up to three examples per source in the signed-in COP. Check both screen sizes. Record late, failed and withheld results separately. Revert both allowlists to the prior 11 and restore the owned images under the release recovery procedure if needed. Preserve existing history and concurrent changes.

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
