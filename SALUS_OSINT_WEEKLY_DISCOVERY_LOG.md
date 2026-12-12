# Salus OSINT Weekly Discovery Log

**Authority:** SAL-D123–SAL-D124. **Handling:** Salus Internal Confidential. **Purpose:** durable evidence for the required weekly worldwide OSINT source-discovery, work-triggered topic expansion and endpoint-register maintenance. **Schedule:** active Codex heartbeat `weekly-salus-osint-source-expansion`, Mondays at 09:00 America/Chicago.

## Completion and counting rule

A scheduled invocation is not a completed run. Completion requires a dated log entry with the exact authoritative source commit, scheduled and actual start/end times, countries/areas and source families screened, queries or directory routes, new/changed/superseded/unavailable dispositions, access barriers, unresolved queue, validations, candidate pull request when applicable and the report delivered to Marc.

The authoritative list total is the number of unique absolute HTTP or HTTPS destinations in `SALUS_OSINT_GLOBAL_ENDPOINT_REGISTER.md` endpoint-table entries after canonicalization. Count a destination once even if it has multiple labels, functions or appearances. Do not count duplicate aliases. Retain superseded and unavailable addresses with their status and replacement lineage unless a separately governed decision removes them from the historical register.

Every completed run tells Marc:

- total unique addresses on the authoritative register;
- addresses added to the authoritative register since the prior completed run;
- addresses changed, relocated or redirected;
- addresses superseded;
- addresses unavailable after permitted recheck;
- candidate addresses pending governed review and merge; and
- material access, cost, rights, security or unresolved-search limits.

## Initial inventory and schedule activation

| Record | Authoritative commit | Address total | Added | Changed | Superseded | Unavailable | Pending review | Evidence and status |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Initial inventory baseline; 2 November 2026 Central | `62bf383dc158aed76f45382ddd691917d470ab1b` | 93 | 0 | 0 | 0 | 0 | 0 | 81 endpoint entries and 93 unique table addresses recomputed from the authoritative register; schedule created active. This is a baseline, not a completed weekly discovery run. |

## Weekly run entries

For each run, add one row and supporting notes. Use `YYYY-MM-DD-WNN` as the run ID, where `NN` distinguishes reruns in the same week.

| Run ID | Scheduled / actual Central time | Exact source commit | Search boundary and routes | Total addresses | Added | Changed | Superseded | Unavailable | Pending review | Candidate PR / validation | Limitations and next proof |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---|
| `2026-12-12-W02` | On demand 12 December 2026, 10:49–11:06 CST discovery. | `0dea3b03dd6b4ebccfc5ab2409514bb8460b754b` | 248 areas × 30 disciplines. Grouped queries and publisher directories. | 3377 on merge | 2914 | 0 | 0 | 0 | 2914 at submission, zero upon verified merge | See PR for current checks, head and receipt. | Partial coverage. See matrix below. |
| `2026-12-12-W01` | On demand 12 December, 10:26–10:30 CST discovery. Monday schedule unchanged. | `4a272775fdcdc3d5becf7ee7b2fe7a98f5e87b1e` | 30 disciplines, UN directories and selected regional and national authorities. | 420 opening, 463 on merge | 43 | 0 | 0 | 0 | 43 at submission, zero upon verified merge | See matching PR for checks and exact readback. | All additions remain Unvetted Candidate. |
| `2026-12-07-W01` | Scheduled 7 December 2026 09:00 CST. Started 11:32 CST. Discovery snapshot 2026-12-07 17:34:18 UTC. | `601c0d0a221ae248dfd82206b2aa2ba6bfc48b3b` | Global directories, selected national and regional routes, and member-neutral topic searches. | 341 effective on merge | 11 | 0 | 0 | 0 | 0 after merge | Reviewed candidate against 330 opening addresses; exact repository check and merge receipt on governed PR. | Scope and access limits below. All eleven remain Unvetted Candidate. |
| `2026-11-30-W01` | Scheduled 30 November 2026 09:00 CST. Started 14:52 CST. Discovery snapshot 2026-11-30 20:55:17 UTC. | `3cce9b88001269a882b92a7d468383b0569dc0a6` | Worldwide directory-level and member-neutral topic searches. See evidence below. | 319 at weekly merge | 7 | 0 | 0 | 0 | 0 | [PR #1340](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1340), merged 30 November 2026 at 15:03 CST as `f0e4605b2d5dac87e9f681020f7a704dc800bfd9`. Exact merge readback verified 291 stable endpoint IDs. See the supporting evidence for subsequent intake. | ITU DataHub and an alternate UN route returned HTTP 403. Coverage and qualification remain bounded. |
| `2026-11-23-W01` | Scheduled 23 November 2026 09:00; actual discovery 08:59–09:05 CST; governed completion 09:14 CST | `44521a45d19669d1470e2f796f789d98dc0ea02b` | UN Member State and UN M49 baseline screened at worldwide directory/API level plus new-work governance, review, evaluation, evidence-quality and editorial-method routes; details below. | 222 | 21 | 0 | 0 | 0 | 0 | [PR #1306](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1306); all eight repository workflows passed at exact head `17305ca9c0631c06d484ab89d20decb7fb49ab0d`; SAL-D140 automatic squash merge `33709568436d413a0a24f3192d397df832db74c7`; governed readback confirmed 194 first-occurrence endpoint records and 222 unique addresses. | No sampled endpoint was classified unavailable. All 21 new addresses are authoritative register entries but remain Unvetted Candidate pending separate human source qualification. Country-level expansion, terms/rate qualification and full availability testing remain bounded follow-up. |
| `2026-11-16-W01` | Scheduled 16 November 2026 09:00; actual discovery 10:21–10:42 CST; governed completion 11:06 CST | `4803f00e1dc44aecacc6c511a67f3d0cd868d29b` | UN Member State and UN M49 baseline screened through global alert/feed, humanitarian-risk, official-statistics, displacement, Microsoft 365 change-tracking, accessibility and new-work topic routes; details below. | 126 | 13 | 1 | 0 | 0 | 0 | [PR #1275](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1275); all six checks passed at head `292ffc22400b9467cba3def309313238cef0aa38`; SAL-D140 automatic squash merge `a8ff1fa5343706ba46de278e399520d022a8b772`; readback confirmed 105 endpoint records and 126 unique addresses. | GDELT data address changed from `www` to canonical non-`www`; no sampled endpoint was unavailable. All 13 new addresses are authoritative register entries but remain `Unvetted Candidate` pending separate source qualification. Country-level originals, exact API/rights/rate qualification and complete availability testing remain bounded follow-up. |
| `2026-11-09-W01` | Scheduled 9 November 2026 09:00; actual discovery 10:21–10:55 CST | `3f089616b8c7736cbf4d0add2964d33afb9f05b9` | UN Member State and UN M49 baseline screened through worldwide authority/data directories; hazard/alert/feed, health, cyber/digital, law/governance, finance/economy, research/method and work-triggered payment/OIDC routes; details below. | 93 | 0 | 0 | 0 | 0 | 20 | [PR #1183](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1183); 98 endpoint rows/IDs, 113 candidate-state unique addresses, table checks and `git diff --check` passed; repository checks pending. | Candidate merge would raise the total to 113. WMO XML feeds were confirmed from the register but not parsed by the browser extractor; UN Data Commons and some IAEA content require JavaScript or may require sign-in. Country-level linked artifacts remain a bounded follow-up queue. |

### Country search evidence 2026-12-12-W02

On-demand country search from 463 to 3377 unique addresses on merge. 2914 additions across 30 disciplines. No prior address changed, superseded or classified unavailable. 1623 of 7,440 country and discipline combinations have at least one mapped lead. The other 5817 need follow-up. All 7,440 remain open for full research verification.

PR #1437 candidate refreshed after development advanced from 0dea3b03dd6b4ebccfc5ab2409514bb8460b754b to cf44598b20fb2c505a79efad71208d15ed7cfc56 through PR #1435 during validation. No address changes in the refresh. Automatic merge paused under SAL-D140. Check PR evidence for owner approval, current tests and final disposition.

The preceding W01 update merged in PR #1430 at 50dedc380731021afa126636d3c80ab109394216. This second on-demand pass preserves those 463 addresses and 422 IDs. Active weekly search updated in place with the country-by-discipline requirement and verified. Next scheduled run 14 December 2026 at 09:00 Central. Public discovery covered local notices, international comparisons, operations, methods, human factors and emerging technologies. Reviewed the standing queue and current records. Private engagements, protected content and the full internal corpus were not inspected. No activation, findings, protected execution or release.

The UN Statistics M49 overview and UN Library current membership directory reconciled to 193 members and 55 other areas. The main UN membership page denied access. Public directories included WHO countries, Canadian travel advisories and UK foreign travel advice. Other routes denied access, including INTERPOL, ILOSTAT, FAOLEX, UNICEF and World Bank country listings. Sampled UNCTAD maritime routes returned 403. That family is flagged LIMIT pending recheck. No bypass. Kosovo and Taiwan are extra travel publisher entries outside the 248, counted only in the global address total.

Exact directory routes used for the baseline and publisher link extraction follow.

- https://unstats.un.org/unsd/methodology/m49/overview/
- https://research.un.org/en/unmembers/currentmembers
- https://www.who.int/countries
- https://travel.gc.ca/travelling/advisories
- https://www.gov.uk/foreign-travel-advice

For each row, the English query was the quoted M49 name (Nauru for Naoero), space and the discipline term. The local query was site: followed by the domain in the matrix, space and the corresponding language term (EN unless otherwise indicated). The sector query was the sector expression, space and the quoted sector name. Search engines pool and truncate grouped responses. Later disciplines were queried again separately as a group. These are submitted routes, not proof of distinct retrieval for each query. No topic is marked complete solely from a search or directory. Indexed leads used host, relevance and URL filters. Ambiguous releases, individual records, sensitive routes and uncertain aliases need further review. Check for false matches and compare later corrections before reliance. The discovery baseline was refreshed before proposing changes to preserve intervening unrelated work. The authoritative register remained at 463. Of the screened publisher leads, 129 were held out for scope, identity or edition review. Deduplication covered known aliases and URL variants. Full content equivalence and all redirects remain unverified. No automatic adverse inference or source qualification.

| Code | Discipline | English | French | Spanish | Portuguese | Arabic | Sector expression | New |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D01 | Protective intelligence | violence prevention community safety strategy | prévention violence | prevención violencia | prevenção violência | منع العنف | site:unicef.org violence prevention | 33 |
| D02 | Geopolitical intelligence | political stability election country report | élections | elecciones | eleições | انتخابات | site:idea.int elections | 82 |
| D03 | Civil unrest and labor disruption | labour disputes strikes statistics | grèves | huelgas | greves | الإضرابات | site:ilo.org labour disputes | 72 |
| D04 | Criminal intelligence | official crime statistics | criminalité | estadísticas criminales | estatísticas criminais | إحصاءات الجريمة | site:unodc.org crime statistics | 42 |
| D05 | Corporate intelligence | business registry company registration | registre commerce | registro mercantil | registo comercial | السجل التجاري | site:worldbank.org business registration | 58 |
| D06 | Investigative research | judiciary court decisions database | jurisprudence | jurisprudencia | jurisprudência | الأحكام القضائية | site:unodc.org justice system | 133 |
| D07 | Financial intelligence | central bank financial stability report | stabilité financière | estabilidad financiera | estabilidade financeira | الاستقرار المالي | site:imf.org financial stability | 95 |
| D08 | Diplomatic intelligence | foreign affairs diplomatic protocol | protocole diplomatique | protocolo diplomático | protocolo diplomático | البروتوكول الدبلوماسي | site:un.org permanent mission diplomatic relations | 22 |
| D09 | Travel intelligence | government travel advisory | conseils voyageurs | avisos de viaje | viagens | إرشادات السفر | site:smartraveller.gov.au travel advice | 638 |
| D10 | Maritime intelligence | maritime authority ports notices | ports maritimes | puertos | portos | الموانئ | site:unctadstat.unctad.org maritime profile | 189 |
| D11 | Rail transportation | rail passenger services railway | chemins de fer | ferrocarril | ferrovias | السكك الحديدية | site:worldbank.org railway project | 28 |
| D12 | Infrastructure resilience | infrastructure resilience report | infrastructures résilience | infraestructura resiliente | infraestrutura resiliente | البنية التحتية | site:undrr.org resilient infrastructure | 9 |
| D13 | Environmental intelligence | air quality environment agency | qualité air | calidad aire | qualidade ar | جودة الهواء | site:unep.org environment air quality | 42 |
| D14 | Public health intelligence | ministry public health bulletins | santé publique | salud pública | saúde pública | الصحة العامة | site:who.int health country profile | 635 |
| D15 | Emergency management | emergency disaster management alerts | protection civile | protección civil | proteção civil | الدفاع المدني | site:ifrc.org disaster response | 84 |
| D16 | Internet and communications | communications regulator internet statistics | télécommunications | telecomunicaciones | telecomunicações | الاتصالات | site:itu.int digital connectivity country profile | 34 |
| D17 | Supply chain intelligence | trade supply chain logistics | logistique | logística | logística | سلاسل الإمداد | site:wto.org trade profile | 6 |
| D18 | Food and water security | drinking water food safety authority | eau potable | agua potable | água potável | مياه الشرب | site:fao.org food security | 61 |
| D19 | Facility intelligence | building standards permits government | normes bâtiment | código de edificación | construção | كود البناء | site:worldbank.org building regulations | 24 |
| D20 | Event intelligence | event safety guidelines mass gatherings | sécurité événements | eventos masivos | eventos | سلامة الفعاليات | site:who.int mass gathering event | 13 |
| D21 | Reputation intelligence | misinformation public communications | désinformation | desinformación | desinformação | التضليل | site:undp.org disinformation | 59 |
| D22 | Media verification | fact check verification journalism | vérification des faits | verificación de hechos | verificação | التحقق من الأخبار | site:unesco.org media literacy fact checking | 14 |
| D23 | Legal and regulatory intelligence | official gazette legislation database | journal officiel | diario oficial | diário oficial | الجريدة الرسمية | site:faolex.fao.org country legislation | 52 |
| D24 | Community intelligence | national statistics census population | recensement | censo población | censo população | التعداد السكاني | site:unfpa.org population census | 198 |
| D25 | Weather and climate | meteorological service climate | météorologie | meteorología | meteorologia | الأرصاد الجوية | site:wmo.int climate national meteorological service | 40 |
| D26 | Insurance and loss intelligence | insurance regulator disaster losses | assurances | seguros | seguros | التأمين | site:worldbank.org disaster risk financing insurance | 23 |
| D27 | Human factors | occupational health fatigue human factors | santé au travail | salud laboral | saúde ocupacional | الصحة المهنية | site:ilo.org occupational safety health | 25 |
| D28 | Business continuity | business continuity disaster recovery guidance | continuité activité | continuidad operativa | continuidade negócios | استمرارية الأعمال | site:undrr.org business continuity | 80 |
| D29 | Historical incident intelligence | disaster after action review lessons | retour expérience catastrophe | lecciones aprendidas desastres | lições aprendidas desastres | الكوارث الدروس المستفادة | site:ifrc.org operation evaluation lessons learned | 27 |
| D30 | Emerging technology | national artificial intelligence strategy | intelligence artificielle | inteligencia artificial | inteligência artificial | الذكاء الاصطناعي | site:unesco.org artificial intelligence readiness | 96 |

Additional geographic searches for dependencies and jurisdictions with incomplete directory listings

- site:gov.je Jersey government statistics
- site:infrastructure.gov.au Cocos Keeling Islands territory services
- site:sysselmesteren.no Governor Svalbard
- site:fws.gov Pacific remote islands monuments
- site:aland.ax åland government
- site:heardisland.antarctica.gov.au heard island management
- site:infrastructure.gov.au Norfolk Island services
- site:infrastructure.gov.au Christmas Island territory services
- site:gov.gg official states Guernsey government
- site:gov.im Isle of Man government statistics
- site:npolar.no Bouvetøya island
- site:government.fo Faroe Islands government
- site:vaticanstate.va governorate Vatican City State
- site:taaf.fr Terres australes antarctiques françaises
- site:gov.ck Cook Islands government
- site:gov.nu Niue government
- site:gov.tk Tokelau government
- site:pcbs.gov.ps statistics bureau Palestine
- Svalbard governor official site sysselmesteren.no
- Pacific Remote Islands Marine National Monument site:fws.gov Pacific islands
- Government of Åland official Åland statistics site:asub.ax
- Heard Island McDonald Islands Australian Antarctic division management plan site:antarctica.gov.au
- site:taaf.fr territoires districts terres australes françaises presentation
- Tokelau government population census site:stats.govt.nz tokelau census
- site:gov.ck ministry finance national statistics Cook islands
- site:infrastructure.gov.au territories regions norfolk island administration

**Country matrix.** One additional global membership directory extends GEO-001 under D02 and is excluded from the country breakdown. Numbers in D columns are counts of provisional routes needing validation, including cross-references. A dash means unresolved, never evidence of absence. Neither status is a completed deep review. For each positive count, follow CT jurisdiction IDs and the D code in the endpoint table, verify local originals and obtain a contrary source. For gaps, repeat as separate queries in the relevant local language, then check national, subnational, administering and regional sources. Check genuinely non-applicable topics individually. Verify authority, dates, cross-border relevance and latest notices. Hold restricted routes. No exclusions assumed. Added counts use a single primary country per address. Changed, superseded and confirmed unavailable are zero throughout. Pending equals additions until verified merge. All remain unvetted afterwards.

| M49 | Area | Member | Sector name | Site | Lang | Added | D01 | D02 | D03 | D04 | D05 | D06 | D07 | D08 | D09 | D10 | D11 | D12 | D13 | D14 | D15 | D16 | D17 | D18 | D19 | D20 | D21 | D22 | D23 | D24 | D25 | D26 | D27 | D28 | D29 | D30 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 012 | Algeria | Y | Algeria | dz | FR | 15 | – | – | 1 | – | 2 | 1 | 1 | – | 3 | – | – | – | – | 4 | 1 | – | – | 2 | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 818 | Egypt | Y | Egypt | gov.eg | AR | 16 | – | – | 1 | – | – | – | – | – | 3 | 1 | 1 | – | 1 | 3 | – | 1 | 3 | – | – | – | 2 | – | 1 | 1 | – | – | – | – | – | – |
| 434 | Libya | Y | Libya | ly | AR | 16 | – | – | – | – | 1 | – | 1 | – | 3 | 1 | – | – | – | 4 | 1 | 1 | – | 2 | – | – | 1 | – | – | 1 | – | – | – | – | – | 1 |
| 504 | Morocco | Y | Morocco | ma | FR | 10 | – | – | – | 1 | – | – | – | – | 3 | – | – | – | – | 3 | – | – | – | – | – | – | – | – | – | 1 | 2 | – | – | – | – | 1 |
| 729 | Sudan | Y | Sudan | sd | AR | 20 | – | – | – | – | – | 2 | 1 | – | 3 | 2 | 2 | – | – | 7 | 1 | – | – | 1 | – | – | – | – | – | 1 | – | 1 | – | – | – | – |
| 788 | Tunisia | Y | Tunisia | tn | FR | 10 | – | – | 1 | – | – | – | 2 | – | 3 | – | – | – | – | 4 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 732 | Western Sahara | – | Western Sahara | eh | EN | 3 | – | – | – | – | – | – | – | – | 1 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 086 | British Indian Ocean Territory | – | British Indian Ocean Territory | io | EN | 4 | – | – | – | – | – | 1 | – | – | 1 | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 108 | Burundi | Y | Burundi | bi | FR | 11 | – | – | – | – | – | 1 | – | – | 4 | 2 | – | – | – | 2 | 1 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 174 | Comoros | Y | Comoros | km | FR | 10 | – | 1 | – | – | 1 | – | – | – | 2 | 1 | – | – | – | 4 | – | – | – | 1 | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 262 | Djibouti | Y | Djibouti | dj | FR | 9 | – | – | – | – | – | – | – | – | 3 | – | – | – | – | 4 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 2 |
| 232 | Eritrea | Y | Eritrea | er | EN | 8 | – | – | – | – | – | – | – | – | 3 | 1 | – | – | – | 3 | – | – | – | 1 | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 231 | Ethiopia | Y | Ethiopia | et | EN | 19 | – | – | – | – | – | – | 1 | – | 3 | 1 | – | – | – | 10 | 1 | – | – | – | – | – | – | – | – | 2 | – | – | 1 | – | 1 | – |
| 260 | French Southern Territories | – | French Southern Territories | tf | FR | 2 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 404 | Kenya | Y | Kenya | go.ke | EN | 19 | – | – | – | – | – | 1 | – | – | 3 | 2 | – | – | – | 4 | 1 | – | – | – | – | – | 1 | – | – | 1 | – | – | – | 2 | – | 5 |
| 450 | Madagascar | Y | Madagascar | mg | FR | 10 | – | – | 1 | – | – | – | – | – | 3 | 2 | – | 1 | – | 2 | – | – | – | – | – | – | – | – | – | 1 | – | – | 1 | – | – | – |
| 454 | Malawi | Y | Malawi | mw | EN | 19 | – | 1 | – | – | 1 | 5 | – | – | 3 | 1 | 1 | – | – | 4 | – | – | – | – | – | – | – | – | – | 2 | 1 | 1 | – | – | – | – |
| 480 | Mauritius | Y | Mauritius | mu | EN | 11 | – | – | 1 | – | – | – | – | – | 3 | 1 | – | – | – | 4 | – | – | – | – | – | – | 1 | – | – | 1 | – | – | 1 | – | – | – |
| 175 | Mayotte | – | Mayotte | yt | FR | 4 | – | – | – | – | – | – | – | – | 2 | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 508 | Mozambique | Y | Mozambique | mz | PT | 10 | – | – | – | – | – | 1 | – | – | 3 | – | – | – | – | 4 | 1 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | 1 | – |
| 638 | Réunion | – | Réunion | re | FR | 4 | – | – | – | – | – | – | – | – | 2 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 646 | Rwanda | Y | Rwanda | rw | EN | 18 | – | – | – | – | – | 1 | – | – | 3 | 2 | – | – | 1 | 4 | – | – | – | 1 | – | – | 1 | – | 1 | 1 | – | – | – | 4 | – | – |
| 690 | Seychelles | Y | Seychelles | sc | EN | 11 | – | – | – | – | 1 | 3 | 1 | – | 3 | 1 | – | – | – | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 706 | Somalia | Y | Somalia | so | EN | 14 | – | – | – | – | 2 | – | – | – | 3 | 1 | – | – | – | 6 | 1 | – | – | – | – | – | – | – | – | 1 | – | 1 | – | – | – | – |
| 728 | South Sudan | Y | South Sudan | ss | EN | 18 | 1 | 2 | – | 1 | – | – | – | – | 3 | – | – | – | – | 4 | – | – | – | 1 | 1 | – | 2 | 3 | – | 2 | – | – | – | – | – | – |
| 800 | Uganda | Y | Uganda | ug | EN | 18 | – | – | – | 1 | 4 | 2 | – | – | 3 | 2 | – | – | – | 3 | – | – | – | – | – | 2 | – | – | – | – | – | – | – | 1 | – | – |
| 834 | United Republic of Tanzania | Y | Tanzania | tz | EN | 22 | – | – | – | 2 | 2 | 6 | – | – | 4 | 1 | – | – | – | 2 | – | 1 | – | – | 1 | – | – | – | – | 2 | – | – | – | 1 | – | – |
| 894 | Zambia | Y | Zambia | zm | EN | 15 | – | 2 | 1 | – | – | – | – | – | 3 | 1 | – | – | – | 5 | – | – | – | – | – | – | – | – | – | 1 | – | 1 | – | 1 | – | 1 |
| 716 | Zimbabwe | Y | Zimbabwe | zw | EN | 14 | – | – | 1 | – | – | – | – | – | 3 | 2 | – | – | – | 3 | 1 | – | – | – | – | – | – | – | – | 2 | – | – | – | – | – | 3 |
| 024 | Angola | Y | Angola | ao | PT | 9 | – | – | – | – | 1 | – | – | – | 3 | – | – | – | – | 4 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | 1 |
| 120 | Cameroon | Y | Cameroon | cm | FR | 10 | – | – | – | 1 | – | – | – | – | 3 | – | – | – | – | 3 | – | – | – | 1 | – | – | 1 | – | – | 1 | 1 | – | – | – | – | – |
| 140 | Central African Republic | Y | Central African Republic | cf | FR | 10 | – | – | – | – | – | – | – | – | 3 | 1 | – | – | – | 5 | – | – | – | 1 | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 148 | Chad | Y | Chad | td | FR | 12 | – | 1 | – | – | – | – | 1 | – | 3 | 1 | – | – | – | 4 | 1 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 178 | Congo | Y | Congo | cg | FR | 9 | – | – | – | – | – | – | 1 | – | 3 | 1 | 1 | – | – | 2 | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | 1 |
| 180 | Democratic Republic of the Congo | Y | Democratic Republic of the Congo | cd | FR | 10 | 2 | – | – | – | – | – | – | – | 2 | – | – | – | – | 4 | – | 1 | – | – | – | – | – | – | – | 1 | – | – | – | – | 1 | – |
| 226 | Equatorial Guinea | Y | Equatorial Guinea | gq | ES | 9 | – | – | 1 | – | – | – | – | 1 | 2 | 1 | – | – | – | 3 | – | – | – | – | – | – | – | – | – | 2 | – | – | – | – | – | – |
| 266 | Gabon | Y | Gabon | ga | FR | 11 | – | – | 1 | – | – | – | – | – | 3 | 1 | – | – | – | 4 | – | – | – | – | – | – | – | – | – | 2 | – | – | – | – | – | 1 |
| 678 | Sao Tome and Principe | Y | Sao Tome and Principe | st | PT | 10 | – | – | – | – | – | – | – | – | 2 | 1 | – | – | – | 5 | – | – | – | 1 | – | – | – | – | – | 1 | – | – | – | – | – | 1 |
| 072 | Botswana | Y | Botswana | bw | EN | 13 | 1 | 1 | 1 | – | – | – | – | – | 3 | 1 | – | – | – | 2 | – | – | – | – | – | – | – | – | – | 3 | – | – | 1 | – | – | – |
| 748 | Eswatini | Y | Eswatini | sz | EN | 15 | – | – | – | – | – | 1 | 5 | 1 | 3 | 1 | – | – | – | 3 | – | – | – | – | – | – | – | – | – | – | – | 1 | 1 | – | – | – |
| 426 | Lesotho | Y | Lesotho | ls | EN | 15 | – | – | – | – | 1 | – | 2 | – | 3 | 1 | – | – | – | 2 | 1 | – | – | 1 | – | – | – | – | – | 1 | 1 | 2 | 1 | – | – | – |
| 516 | Namibia | Y | Namibia | na | EN | 8 | – | – | 1 | – | – | – | – | – | 3 | – | – | – | – | 4 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 710 | South Africa | Y | South Africa | gov.za | EN | 15 | 2 | – | – | 3 | – | – | – | – | 3 | – | – | – | – | 3 | 1 | – | – | – | – | – | 2 | – | – | 1 | – | 1 | – | – | – | – |
| 204 | Benin | Y | Benin | bj | FR | 8 | – | – | – | – | – | – | – | – | 3 | – | – | – | – | 2 | – | – | – | – | – | – | – | – | 1 | 1 | – | – | 1 | – | – | 1 |
| 854 | Burkina Faso | Y | Burkina Faso | bf | FR | 12 | – | – | – | – | – | – | – | – | 6 | – | – | – | – | 4 | – | – | – | 1 | – | – | – | – | 1 | 1 | – | – | – | – | – | – |
| 132 | Cabo Verde | Y | Cabo Verde | cv | PT | 11 | – | 1 | – | – | – | – | – | – | 2 | 1 | – | – | 1 | 6 | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – |
| 384 | Côte d’Ivoire | Y | Côte d'Ivoire | ci | FR | 8 | – | – | – | – | – | – | – | – | 4 | – | – | – | – | 3 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | 1 |
| 270 | Gambia | Y | Gambia | gm | EN | 11 | – | – | – | – | – | 1 | – | – | 3 | 1 | – | – | – | 3 | 1 | – | – | – | – | – | 1 | – | – | 2 | – | – | – | – | – | – |
| 288 | Ghana | Y | Ghana | gh | EN | 19 | – | 1 | 1 | – | – | 2 | 2 | – | 3 | – | 3 | – | 1 | 2 | 1 | – | – | 1 | – | – | – | – | – | 1 | – | – | 1 | – | – | 1 |
| 324 | Guinea | Y | Guinea | gn | FR | 16 | – | 2 | 1 | – | – | – | 1 | – | 3 | 1 | – | – | – | 1 | – | – | – | – | – | – | – | – | 1 | 2 | 1 | – | – | – | – | 3 |
| 624 | Guinea-Bissau | Y | Guinea-Bissau | gw | PT | 5 | 1 | – | – | – | – | – | – | – | 2 | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 430 | Liberia | Y | Liberia | lr | EN | 13 | – | – | – | – | – | – | – | – | 3 | 1 | – | – | – | 3 | – | – | – | 3 | – | – | – | – | – | 3 | – | – | – | 1 | – | – |
| 466 | Mali | Y | Mali | ml | FR | 9 | – | – | – | 1 | – | – | – | – | 3 | – | – | – | – | 3 | 1 | – | – | – | – | – | – | – | – | 1 | – | – | 1 | – | – | – |
| 478 | Mauritania | Y | Mauritania | mr | EN | 9 | – | – | – | – | – | – | – | – | 3 | – | – | – | – | 4 | – | – | – | – | – | – | – | – | 1 | 1 | – | – | – | – | – | 1 |
| 562 | Niger | Y | Niger | ne | FR | 11 | – | – | – | 1 | – | – | – | – | 3 | 2 | – | – | – | 4 | – | – | – | – | – | – | – | – | – | 2 | – | – | – | – | – | – |
| 566 | Nigeria | Y | Nigeria | gov.ng | EN | 21 | – | 1 | 1 | 1 | – | 1 | 1 | – | 4 | – | 2 | – | – | 3 | – | – | – | – | – | 1 | – | – | – | 1 | – | – | – | 2 | – | 4 |
| 654 | Saint Helena | – | Saint Helena | sh | EN | 5 | – | – | – | – | – | – | – | – | 1 | 3 | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – |
| 686 | Senegal | Y | Senegal | sn | FR | 11 | – | 1 | 1 | – | – | – | – | – | 3 | 1 | – | – | 1 | 3 | 1 | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – |
| 694 | Sierra Leone | Y | Sierra Leone | sl | EN | 18 | – | 1 | – | 2 | 2 | 2 | – | – | 3 | – | – | – | – | 4 | – | – | – | – | 1 | – | 1 | – | – | 1 | – | – | – | 1 | – | 1 |
| 768 | Togo | Y | Togo | tg | FR | 13 | – | – | – | – | – | – | 1 | – | 2 | 1 | – | – | – | 3 | – | – | – | 1 | – | – | – | – | 2 | 3 | – | – | – | – | – | 1 |
| 660 | Anguilla | – | Anguilla | ai | EN | 8 | – | – | – | 1 | – | – | – | – | 2 | 2 | – | – | – | 2 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 028 | Antigua and Barbuda | Y | Antigua and Barbuda | ag | EN | 11 | – | – | 1 | – | – | – | – | – | 2 | 2 | – | – | – | 3 | – | – | – | – | – | 1 | – | – | 1 | 2 | – | – | – | – | – | – |
| 533 | Aruba | – | Aruba | aw | EN | 6 | – | – | – | – | – | – | – | – | 2 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 3 | – | – | – | – | – |
| 044 | Bahamas | Y | Bahamas | bs | EN | 11 | 1 | – | – | – | – | – | 1 | – | 3 | – | – | – | – | 4 | – | – | – | – | – | – | – | – | – | 1 | 1 | – | – | 1 | – | – |
| 052 | Barbados | Y | Barbados | bb | EN | 20 | – | – | 1 | – | – | 1 | 5 | – | 2 | 1 | – | – | 1 | 3 | – | – | – | – | 3 | – | 1 | – | – | 1 | 1 | – | – | 1 | – | – |
| 535 | Bonaire, Sint Eustatius and Saba | – | Bonaire | bq | EN | 4 | – | – | – | – | – | – | – | – | 2 | 1 | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 092 | British Virgin Islands | – | British Virgin Islands | vg | EN | 9 | – | – | – | – | – | 1 | – | – | 2 | – | – | – | – | 1 | 3 | – | – | – | – | – | – | – | 2 | – | – | – | – | – | – | – |
| 136 | Cayman Islands | – | Cayman Islands | ky | EN | 3 | – | – | – | – | – | – | – | – | 2 | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – |
| 192 | Cuba | Y | Cuba | cu | ES | 9 | – | – | – | – | – | – | – | 1 | 3 | – | – | – | – | 2 | 2 | – | – | 1 | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 531 | Curaçao | – | Curaçao | cw | EN | 12 | – | – | – | – | – | – | 6 | – | 2 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 2 | – | 1 |
| 212 | Dominica | Y | Dominica | dm | EN | 14 | – | – | – | – | 1 | – | – | – | 2 | – | – | 1 | – | 3 | 4 | – | – | – | 1 | – | – | – | 1 | 1 | 1 | – | – | – | – | – |
| 214 | Dominican Republic | Y | Dominican Republic | do | ES | 10 | – | – | – | – | – | – | – | – | 3 | 1 | – | – | – | 2 | 1 | 1 | – | 1 | – | – | 1 | – | – | – | – | – | – | – | – | 1 |
| 308 | Grenada | Y | Grenada | gd | EN | 7 | – | – | – | – | – | – | – | – | 2 | – | – | 1 | – | 3 | – | – | – | – | – | – | – | – | – | 1 | – | 1 | – | – | – | – |
| 312 | Guadeloupe | – | Guadeloupe | gp | FR | 4 | – | – | – | – | – | – | – | – | 2 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 332 | Haiti | Y | Haiti | ht | FR | 14 | – | – | – | – | – | – | – | – | 3 | 1 | – | – | – | 6 | – | 2 | – | – | – | – | – | – | 1 | 2 | – | – | – | – | – | – |
| 388 | Jamaica | Y | Jamaica | jm | EN | 14 | – | – | – | – | – | 1 | – | – | 3 | 1 | – | – | – | 2 | 1 | – | – | – | – | – | – | 1 | – | 1 | – | 1 | – | 2 | 2 | – |
| 474 | Martinique | – | Martinique | mq | FR | 4 | – | – | – | – | – | – | – | – | 2 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 500 | Montserrat | – | Montserrat | ms | EN | 8 | – | – | – | – | – | – | – | – | 2 | 2 | – | – | – | 1 | 1 | – | – | – | – | – | – | – | – | 1 | – | – | – | 1 | – | – |
| 630 | Puerto Rico | – | Puerto Rico | pr.gov | ES | 16 | 1 | 2 | 1 | – | – | – | – | – | 1 | 2 | – | – | 1 | 2 | 1 | 1 | – | 1 | – | – | – | – | – | 1 | – | – | – | 1 | 1 | – |
| 652 | Saint Barthélemy | – | Saint Barthélemy | bl | FR | 3 | – | – | – | – | – | – | – | – | 1 | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 659 | Saint Kitts and Nevis | Y | Saint Kitts and Nevis | kn | EN | 7 | – | – | – | – | 1 | – | – | – | 2 | 1 | – | – | – | 3 | – | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – |
| 662 | Saint Lucia | Y | Saint Lucia | lc | EN | 12 | – | – | – | – | 1 | – | – | 1 | 2 | 1 | – | – | – | 2 | 2 | – | – | – | – | – | – | – | – | 1 | 2 | 1 | – | – | – | – |
| 663 | Saint Martin (French Part) | – | Saint Martin | mf | FR | 5 | – | – | – | – | – | – | – | – | 2 | 2 | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 670 | Saint Vincent and the Grenadines | Y | Saint Vincent and the Grenadines | vc | EN | 8 | – | 1 | – | – | – | – | 1 | – | 2 | 1 | – | – | – | 2 | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 534 | Sint Maarten (Dutch part) | – | Sint Maarten | sx | EN | 5 | – | – | – | – | – | – | – | – | 2 | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 780 | Trinidad and Tobago | Y | Trinidad and Tobago | tt | EN | 18 | – | – | 1 | – | 5 | – | – | – | 3 | 1 | – | – | – | 3 | 2 | – | – | – | – | – | – | – | – | 1 | 3 | – | – | – | – | – |
| 796 | Turks and Caicos Islands | – | Turks and Caicos Islands | tc | EN | 8 | – | – | – | 1 | – | – | 1 | – | 2 | 3 | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 850 | United States Virgin Islands | – | United States Virgin Islands | vi.gov | EN | 5 | – | – | – | – | – | – | – | – | 1 | 1 | – | – | 1 | – | – | – | – | 1 | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 084 | Belize | Y | Belize | bz | EN | 13 | – | – | – | 1 | – | 3 | – | – | 3 | – | – | – | – | 2 | – | – | – | – | 2 | – | – | – | – | 1 | 1 | 1 | – | – | – | – |
| 188 | Costa Rica | Y | Costa Rica | cr | ES | 15 | – | – | – | – | – | 4 | – | – | 3 | – | – | – | – | 3 | 1 | 2 | – | – | – | – | – | – | – | 1 | – | – | – | – | – | 2 |
| 222 | El Salvador | Y | El Salvador | sv | ES | 17 | 1 | 2 | 1 | – | – | 1 | – | – | 3 | – | – | – | 1 | 3 | 1 | 1 | – | – | – | – | – | – | 1 | 1 | 1 | – | – | – | – | 1 |
| 320 | Guatemala | Y | Guatemala | gt | ES | 17 | 1 | 3 | 1 | – | 2 | 1 | 1 | – | 3 | – | – | – | – | 2 | – | – | – | – | – | 1 | – | – | – | – | 1 | – | – | – | 1 | 2 |
| 340 | Honduras | Y | Honduras | hn | ES | 16 | 1 | 3 | 1 | – | – | 3 | 1 | – | 3 | – | 1 | – | – | 2 | – | – | – | – | – | – | – | – | 1 | – | – | 1 | – | – | – | – |
| 484 | Mexico | Y | Mexico | gob.mx | ES | 25 | 3 | 1 | 1 | 1 | – | – | – | – | 3 | 1 | – | – | 2 | 5 | 1 | 1 | – | – | – | – | – | – | 1 | 1 | 1 | – | – | 1 | – | 3 |
| 558 | Nicaragua | Y | Nicaragua | ni | ES | 15 | – | – | – | – | – | 1 | 4 | – | 3 | – | – | – | – | 3 | – | 1 | – | – | – | – | – | – | – | 1 | 1 | – | – | – | 1 | 1 |
| 591 | Panama | Y | Panama | pa | ES | 15 | 1 | 1 | 1 | 1 | – | 1 | – | 1 | 3 | 1 | – | – | – | 2 | 2 | – | – | – | – | – | 1 | – | – | 1 | – | – | – | – | – | – |
| 032 | Argentina | Y | Argentina | gob.ar | ES | 24 | – | 2 | 1 | 1 | – | 1 | 1 | – | 3 | 1 | 1 | 1 | – | 3 | – | – | – | – | 2 | – | 1 | – | – | 1 | – | – | – | – | 3 | 3 |
| 068 | Bolivia (Plurinational State of) | Y | Bolivia | bo | ES | 11 | – | – | – | – | – | 1 | – | – | 3 | 1 | – | – | – | 4 | – | 1 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | 1 |
| 074 | Bouvet Island | – | Bouvet Island | bv | EN | 3 | – | – | – | – | – | – | – | – | – | 2 | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – |
| 076 | Brazil | Y | Brazil | gov.br | PT | 25 | – | 1 | 1 | – | – | – | 4 | – | 3 | 1 | – | – | 4 | 3 | – | – | – | – | – | – | 5 | – | 3 | 1 | – | – | – | – | – | – |
| 152 | Chile | Y | Chile | cl | ES | 17 | – | – | – | – | – | 1 | – | – | 3 | – | – | 1 | 1 | 5 | – | – | – | – | – | 1 | 2 | – | – | 2 | – | – | – | – | – | 2 |
| 170 | Colombia | Y | Colombia | gov.co | ES | 24 | – | 5 | 1 | – | – | – | – | – | 3 | – | – | – | 2 | 4 | – | – | – | – | – | 1 | – | – | 1 | 1 | – | – | 1 | – | 4 | 2 |
| 218 | Ecuador | Y | Ecuador | ec | ES | 14 | – | 2 | – | – | – | 1 | – | – | 3 | – | – | – | – | 4 | – | 1 | – | – | – | – | 3 | – | – | 1 | – | – | – | – | – | – |
| 238 | Falkland Islands (Malvinas) | – | Falkland Islands | fk | EN | 7 | – | – | – | – | – | 2 | – | – | 2 | 2 | – | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 254 | French Guiana | – | French Guiana | gf | FR | 6 | – | – | – | – | – | – | – | – | 2 | 2 | – | – | – | – | 1 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 328 | Guyana | Y | Guyana | gy | EN | 12 | – | – | – | – | – | 2 | 2 | – | 3 | 1 | – | – | – | 2 | – | – | – | 1 | – | – | – | – | 1 | 1 | 1 | – | – | – | – | – |
| 600 | Paraguay | Y | Paraguay | py | ES | 17 | – | – | – | – | – | 1 | 1 | – | 3 | – | – | – | 4 | 3 | – | – | – | – | – | – | 1 | – | – | 1 | 1 | – | – | – | 2 | 1 |
| 604 | Peru | Y | Peru | gob.pe | ES | 24 | – | 6 | – | – | – | 2 | 1 | – | 3 | 1 | – | – | 1 | 3 | – | 1 | – | – | – | – | 1 | – | – | 1 | – | – | – | – | 3 | 2 |
| 239 | South Georgia and the South Sandwich Islands | – | South Georgia and the South Sandwich Islands | gs | EN | 3 | – | – | – | – | – | – | – | – | 1 | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 740 | Suriname | Y | Suriname | sr | EN | 4 | – | – | – | – | – | – | – | – | 2 | – | – | – | – | 2 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 858 | Uruguay | Y | Uruguay | uy | ES | 6 | – | – | – | – | – | – | – | – | 3 | 1 | – | – | – | 2 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 862 | Venezuela (Bolivarian Republic of) | Y | Venezuela | ve | ES | 9 | – | 1 | – | – | – | – | – | – | 3 | – | – | – | – | 3 | 2 | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – |
| 060 | Bermuda | – | Bermuda | bm | EN | 11 | – | – | – | 2 | – | – | – | – | 2 | 1 | – | – | – | 2 | – | – | – | – | 1 | – | 1 | – | 1 | 1 | – | – | – | – | – | – |
| 124 | Canada | Y | Canada | gc.ca | EN | 17 | – | – | 2 | 2 | – | – | – | – | 3 | – | – | – | – | 3 | – | – | – | – | – | 1 | 5 | – | – | – | – | – | – | 3 | – | 1 |
| 304 | Greenland | – | Greenland | gl | EN | 1 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 666 | Saint Pierre and Miquelon | – | Saint Pierre and Miquelon | pm | FR | 3 | – | – | – | – | – | – | – | – | 2 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 840 | United States of America | Y | United States | gov | EN | 21 | 3 | – | 1 | 1 | – | 2 | 4 | – | 3 | 1 | – | – | – | 4 | – | – | – | – | – | – | – | – | – | – | – | – | – | 2 | 1 | – |
| 010 | Antarctica | – | Antarctica | aq | EN | 4 | – | – | – | – | – | – | – | – | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 2 | – | – | – | – | – |
| 398 | Kazakhstan | Y | Kazakhstan | kz | EN | 11 | – | – | – | – | – | – | – | – | 3 | 2 | – | – | – | 4 | – | – | – | – | – | – | – | – | – | 1 | – | 1 | – | – | – | 1 |
| 417 | Kyrgyzstan | Y | Kyrgyzstan | kg | EN | 8 | – | – | – | – | – | – | – | – | 2 | 1 | – | – | – | 5 | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – | – |
| 762 | Tajikistan | Y | Tajikistan | tj | EN | 12 | – | – | – | – | – | – | – | – | 3 | 1 | – | – | 1 | 5 | – | – | – | – | – | – | – | – | – | 1 | – | 1 | – | – | 1 | – |
| 795 | Turkmenistan | Y | Turkmenistan | tm | EN | 19 | – | – | – | – | – | – | – | – | 3 | 1 | 1 | – | – | 8 | – | – | – | – | – | – | – | – | – | 5 | – | – | – | – | – | 2 |
| 860 | Uzbekistan | Y | Uzbekistan | uz | EN | 10 | – | – | – | – | – | 1 | – | – | 3 | – | – | – | – | 6 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 156 | China | Y | China | gov.cn | EN | 13 | – | 1 | – | – | – | 1 | – | 1 | 3 | – | – | – | – | 4 | – | – | – | – | – | – | – | 1 | – | 2 | – | – | 1 | – | – | – |
| 344 | China, Hong Kong Special Administrative Region | – | Hong Kong | gov.hk | EN | 14 | – | – | 1 | – | – | 1 | 3 | – | 3 | – | – | – | – | – | 2 | – | – | 1 | – | 1 | – | – | – | 1 | – | – | – | 2 | – | – |
| 446 | China, Macao Special Administrative Region | – | Macao | mo | EN | 5 | – | – | – | – | 1 | – | – | – | 2 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | 1 | – | – |
| 408 | Democratic People's Republic of Korea | Y | Democratic People's Republic of Korea | kp | EN | 6 | – | – | – | – | – | – | – | – | 2 | – | – | – | – | 5 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 392 | Japan | Y | Japan | go.jp | EN | 17 | – | 1 | 1 | – | – | 2 | – | – | 3 | 1 | – | – | – | 4 | – | – | – | – | – | – | – | – | 1 | 1 | 1 | – | – | 3 | – | – |
| 496 | Mongolia | Y | Mongolia | mn | EN | 12 | – | – | – | – | – | – | – | – | 3 | 1 | 1 | – | – | 3 | 1 | – | – | – | – | – | – | 1 | – | 1 | – | – | 1 | – | 1 | – |
| 410 | Republic of Korea | Y | Republic of Korea | go.kr | EN | 10 | – | 1 | – | 1 | – | 2 | – | – | 2 | – | – | – | – | 3 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 |
| 096 | Brunei Darussalam | Y | Brunei | bn | EN | 14 | – | – | – | – | 2 | 2 | – | – | 3 | 3 | – | – | – | 3 | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | 1 | – |
| 116 | Cambodia | Y | Cambodia | kh | EN | 18 | – | 1 | – | – | 2 | 1 | 1 | – | 3 | – | 1 | – | – | 4 | – | 1 | – | – | – | – | – | – | 2 | 2 | – | – | – | – | – | 1 |
| 360 | Indonesia | Y | Indonesia | go.id | EN | 19 | – | – | – | – | – | – | 1 | – | 2 | 1 | 1 | – | – | 4 | 2 | – | – | – | – | – | 1 | – | – | 1 | – | 1 | – | 5 | 1 | – |
| 418 | Lao People's Democratic Republic | Y | Laos | la | EN | 6 | – | – | – | – | – | – | – | – | 3 | – | – | – | – | 2 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 458 | Malaysia | Y | Malaysia | gov.my | EN | 13 | – | – | – | 1 | 3 | – | – | – | 3 | – | – | – | – | 3 | 1 | – | – | 2 | – | – | – | – | – | – | – | – | – | 1 | – | – |
| 104 | Myanmar | Y | Myanmar | mm | EN | 16 | – | 3 | – | – | – | – | – | – | 3 | 1 | – | – | – | 4 | – | – | – | 1 | – | – | 2 | – | – | 1 | – | – | 2 | – | – | – |
| 608 | Philippines | Y | Philippines | gov.ph | EN | 19 | – | 2 | 2 | – | – | 2 | 1 | – | 3 | – | – | – | – | 4 | – | – | – | – | – | – | – | 1 | – | 1 | – | 1 | – | 2 | – | 1 |
| 702 | Singapore | Y | Singapore | gov.sg | EN | 22 | – | – | – | – | – | 1 | – | – | 4 | 1 | – | – | – | 3 | – | – | – | 3 | – | – | 1 | – | – | 1 | – | – | – | 7 | – | 2 |
| 764 | Thailand | Y | Thailand | go.th | EN | 14 | – | – | 1 | – | – | – | – | – | 3 | 1 | – | – | – | 5 | – | – | – | 1 | – | – | 1 | – | – | 1 | – | – | – | 1 | – | 1 |
| 626 | Timor-Leste | Y | Timor-Leste | tl | PT | 11 | 1 | – | – | – | – | – | – | – | 3 | 1 | – | – | 1 | 3 | – | 1 | – | – | – | – | – | – | – | 2 | – | – | – | – | – | – |
| 704 | Viet Nam | Y | Viet Nam | gov.vn | EN | 10 | – | – | – | – | – | – | – | 1 | 2 | 1 | – | – | – | 3 | 1 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | 2 |
| 004 | Afghanistan | Y | Afghanistan | af | EN | 16 | – | – | – | – | 1 | – | – | – | 3 | 1 | – | – | – | 7 | 2 | – | – | 2 | – | – | – | – | 1 | – | – | – | – | – | – | – |
| 050 | Bangladesh | Y | Bangladesh | gov.bd | EN | 11 | 1 | – | – | 2 | – | – | – | – | 3 | 1 | – | – | 1 | 3 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 064 | Bhutan | Y | Bhutan | bt | EN | 14 | – | – | – | – | 1 | 1 | – | – | 4 | 1 | – | 1 | – | 3 | – | – | – | 1 | – | – | – | – | – | 2 | – | – | – | – | – | 1 |
| 356 | India | Y | India | gov.in | EN | 16 | – | – | – | – | – | – | – | – | 3 | 1 | 2 | – | – | 4 | 2 | – | – | – | 1 | 1 | – | – | – | 1 | 1 | – | – | 1 | – | – |
| 364 | Iran (Islamic Republic of) | Y | Iran | ir | EN | 4 | – | – | – | – | – | – | – | – | 2 | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 462 | Maldives | Y | Maldives | mv | EN | 16 | 2 | – | – | 1 | – | – | – | – | 3 | 1 | – | – | – | 4 | 1 | – | – | – | – | – | – | – | – | 1 | 1 | – | – | 2 | – | 1 |
| 524 | Nepal | Y | Nepal | np | EN | 14 | – | – | 1 | 1 | – | – | – | – | 4 | – | – | – | – | 3 | – | – | – | – | – | – | – | – | – | 3 | – | – | 2 | – | 1 | – |
| 586 | Pakistan | Y | Pakistan | gov.pk | EN | 14 | – | – | 1 | 1 | – | 1 | – | – | 3 | – | – | – | – | 3 | 2 | – | – | – | – | – | 1 | 1 | – | 2 | – | – | – | – | – | – |
| 144 | Sri Lanka | Y | Sri Lanka | lk | EN | 15 | – | – | – | – | – | 1 | 2 | – | 3 | 1 | – | – | – | 3 | 2 | – | – | – | – | – | – | – | – | 2 | – | – | – | 1 | – | 2 |
| 051 | Armenia | Y | Armenia | am | EN | 10 | – | – | – | – | – | – | – | – | 3 | – | – | – | – | 7 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 031 | Azerbaijan | Y | Azerbaijan | az | EN | 11 | – | – | – | – | – | – | 1 | – | 3 | – | 1 | – | – | 4 | – | – | – | 1 | – | – | – | – | – | 1 | – | – | – | – | – | 1 |
| 048 | Bahrain | Y | Bahrain | bh | AR | 14 | – | – | – | – | – | – | 1 | 1 | 3 | 1 | 1 | – | – | 7 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – |
| 196 | Cyprus | Y | Cyprus | cy | EN | 25 | – | – | – | 2 | – | 1 | 5 | – | 3 | 1 | – | – | 2 | 9 | – | – | – | – | 1 | – | – | – | – | 1 | – | – | – | – | – | 1 |
| 268 | Georgia | Y | Georgia | ge | EN | 17 | – | – | – | – | 2 | 2 | 2 | – | 3 | – | 1 | – | – | 4 | – | 1 | – | – | – | – | 1 | 1 | – | 1 | – | – | – | – | – | – |
| 368 | Iraq | Y | Iraq | iq | AR | 9 | – | – | – | – | – | – | – | – | 3 | 1 | 1 | – | – | 2 | – | – | – | – | – | – | – | – | 1 | 1 | – | 1 | – | – | – | – |
| 376 | Israel | Y | Israel | gov.il | EN | 21 | 1 | 1 | 1 | 1 | – | 2 | 1 | – | 2 | – | – | – | – | 6 | – | 1 | – | 3 | – | – | – | – | – | 2 | 1 | – | – | – | – | – |
| 400 | Jordan | Y | Jordan | jo | AR | 16 | – | – | – | – | – | – | 2 | – | 3 | 1 | – | – | – | 5 | – | – | – | – | – | – | – | – | 2 | 2 | – | – | – | 1 | – | 1 |
| 414 | Kuwait | Y | Kuwait | kw | AR | 20 | – | – | – | – | – | – | 2 | – | 4 | – | – | – | 2 | 4 | – | 1 | – | 1 | – | – | – | – | – | 1 | – | 5 | – | – | – | 1 |
| 422 | Lebanon | Y | Lebanon | lb | AR | 16 | – | – | – | – | 1 | – | – | – | 3 | – | – | – | – | 3 | 2 | – | – | – | 1 | – | – | 2 | 2 | – | – | – | 1 | – | – | 2 |
| 512 | Oman | Y | Oman | om | AR | 13 | – | – | – | – | – | – | 2 | – | 5 | 1 | – | – | – | 2 | – | – | – | – | 1 | – | – | – | – | 1 | 1 | – | – | – | – | 1 |
| 634 | Qatar | Y | Qatar | qa | AR | 26 | – | – | 1 | – | – | 3 | 1 | – | 3 | 1 | – | – | – | 4 | – | – | – | – | – | – | – | 1 | 7 | – | – | – | 2 | 2 | – | 2 |
| 682 | Saudi Arabia | Y | Saudi Arabia | gov.sa | AR | 26 | – | – | – | – | 2 | 3 | 4 | – | 3 | 2 | – | – | 1 | 2 | – | – | 3 | – | 1 | – | – | – | 1 | 1 | 1 | – | – | 2 | – | – |
| 275 | State of Palestine | – | Palestine | gov.ps | AR | 12 | – | 2 | – | – | – | 2 | – | – | 2 | 1 | – | – | – | 2 | – | 1 | – | – | – | – | – | – | – | 1 | – | – | – | – | 1 | – |
| 760 | Syrian Arab Republic | Y | Syria | sy | AR | 7 | – | – | – | – | – | – | – | – | 3 | – | 1 | – | – | 3 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 792 | Türkiye | Y | Türkiye | gov.tr | EN | 15 | – | – | – | – | – | – | 1 | – | 3 | 1 | – | – | – | 3 | 1 | – | – | – | 1 | – | 1 | – | 1 | 1 | – | – | – | 1 | – | 2 |
| 784 | United Arab Emirates | Y | United Arab Emirates | gov.ae | AR | 22 | – | – | – | – | – | 3 | – | – | 3 | – | – | – | 1 | 3 | – | 1 | – | – | – | – | – | – | 1 | 1 | – | – | – | 10 | – | – |
| 887 | Yemen | Y | Yemen | ye | AR | 11 | – | – | – | – | 1 | 1 | – | – | 3 | – | – | – | – | 5 | 1 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 112 | Belarus | Y | Belarus | by | EN | 11 | – | – | 1 | – | – | – | – | – | 3 | 1 | – | – | – | 7 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 100 | Bulgaria | Y | Bulgaria | bg | EN | 13 | – | – | 1 | – | – | 1 | – | 1 | 3 | – | – | – | – | 7 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – |
| 203 | Czechia | Y | Czechia | cz | EN | 10 | – | – | 1 | – | – | – | – | 2 | 2 | 1 | – | – | – | 4 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 348 | Hungary | Y | Hungary | hu | EN | 13 | – | – | 1 | – | – | 2 | – | – | 3 | 2 | – | – | – | 6 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 616 | Poland | Y | Poland | gov.pl | EN | 16 | – | 1 | 1 | – | – | – | – | 3 | 3 | 1 | – | – | – | 6 | – | – | – | – | – | 1 | – | – | 1 | – | – | – | – | – | – | – |
| 498 | Republic of Moldova | Y | Moldova | md | EN | 12 | – | – | – | – | – | – | – | – | 3 | 1 | – | – | – | 5 | – | 1 | – | 1 | – | – | – | – | 1 | 1 | – | – | – | – | – | – |
| 642 | Romania | Y | Romania | ro | EN | 15 | 1 | 1 | 2 | – | – | – | – | – | 3 | – | – | – | – | 6 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | 1 |
| 643 | Russian Federation | Y | Russia | gov.ru | EN | 7 | – | – | 1 | – | – | – | – | – | 3 | – | – | – | – | 1 | 1 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – |
| 703 | Slovakia | Y | Slovakia | sk | EN | 13 | – | – | 1 | – | – | 1 | – | – | 3 | 1 | – | – | – | 6 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 804 | Ukraine | Y | Ukraine | gov.ua | EN | 17 | – | 3 | – | – | – | 2 | – | – | 3 | – | – | – | – | 5 | – | 1 | – | 1 | – | – | – | 1 | – | 1 | 1 | – | – | – | – | – |
| 248 | Åland Islands | – | Åland Islands | ax | EN | 3 | – | – | – | – | – | – | – | – | – | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 208 | Denmark | Y | Denmark | dk | EN | 14 | – | – | 1 | – | – | 2 | – | – | 3 | 1 | – | – | – | 7 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 233 | Estonia | Y | Estonia | ee | EN | 14 | – | – | 1 | – | – | 1 | – | – | 3 | – | – | – | – | 8 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | 1 |
| 234 | Faroe Islands | – | Faroe Islands | fo | EN | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 246 | Finland | Y | Finland | fi | EN | 8 | – | – | – | – | – | – | – | – | 3 | 1 | – | – | – | 4 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 831 | Guernsey | – | Guernsey | gg | EN | 3 | – | – | – | – | – | 1 | – | – | – | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 352 | Iceland | Y | Iceland | is | EN | 12 | – | – | – | – | – | – | – | – | 3 | – | – | – | – | 8 | – | – | – | – | – | – | – | – | 1 | 1 | – | – | – | – | – | – |
| 372 | Ireland | Y | Ireland | gov.ie | EN | 28 | 3 | 1 | 1 | – | 1 | – | – | – | 3 | 2 | – | – | – | 9 | – | – | – | 1 | – | – | 1 | – | – | 1 | – | – | – | 1 | – | 5 |
| 833 | Isle of Man | – | Isle of Man | im | EN | 7 | – | 2 | 1 | – | 2 | – | 1 | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 832 | Jersey | – | Jersey | je | EN | 8 | – | – | – | – | – | – | 1 | – | – | – | – | – | 1 | 1 | 1 | – | – | 1 | – | – | – | – | 1 | 1 | – | – | – | 2 | – | – |
| 428 | Latvia | Y | Latvia | lv | EN | 9 | – | 1 | 1 | – | – | – | – | – | 3 | – | – | – | – | 5 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 440 | Lithuania | Y | Lithuania | lt | EN | 14 | – | – | 3 | – | – | – | – | – | 3 | – | – | – | – | 8 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 578 | Norway | Y | Norway | no | EN | 12 | – | – | – | – | – | – | – | – | 3 | – | – | – | – | 8 | – | – | – | 1 | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 744 | Svalbard and Jan Mayen Islands | – | Svalbard and Jan Mayen Islands | sj | EN | 2 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 752 | Sweden | Y | Sweden | se | EN | 13 | – | – | 1 | – | – | – | – | – | 3 | 1 | – | – | – | 8 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 826 | United Kingdom of Great Britain and Northern Ireland | Y | United Kingdom | gov.uk | EN | 19 | 4 | – | – | 2 | – | 1 | – | – | 2 | 1 | 1 | – | – | 8 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 008 | Albania | Y | Albania | al | EN | 12 | – | – | 1 | – | – | – | 1 | – | 3 | – | – | – | – | 6 | – | 1 | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 020 | Andorra | Y | Andorra | ad | EN | 12 | – | – | – | – | – | – | – | – | 2 | 1 | – | – | – | 8 | – | 1 | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 070 | Bosnia and Herzegovina | Y | Bosnia and Herzegovina | ba | EN | 8 | – | – | – | – | – | – | – | – | 3 | – | 1 | – | – | 5 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 191 | Croatia | Y | Croatia | hr | EN | 15 | – | – | 1 | – | – | – | – | 2 | 3 | – | – | – | – | 9 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 292 | Gibraltar | – | Gibraltar | gi | EN | 6 | – | – | – | – | – | 1 | – | – | 2 | 1 | – | – | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 300 | Greece | Y | Greece | gov.gr | EN | 14 | – | 1 | 1 | – | – | – | – | – | 3 | 1 | – | – | – | 8 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 336 | Holy See | – | Holy See | va | EN | 3 | – | – | – | – | – | – | – | – | – | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 380 | Italy | Y | Italy | gov.it | EN | 12 | – | – | – | – | – | – | – | – | 3 | – | – | 1 | – | 6 | – | – | – | 1 | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 470 | Malta | Y | Malta | mt | EN | 12 | – | – | – | 1 | – | 2 | – | 1 | 3 | – | – | – | – | 5 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 499 | Montenegro | Y | Montenegro | me | EN | 10 | 1 | – | – | – | – | – | – | 1 | 3 | – | – | – | – | 5 | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – |
| 807 | North Macedonia | Y | North Macedonia | mk | EN | 13 | – | 1 | – | – | – | – | 1 | – | 3 | 1 | – | – | – | 5 | – | 1 | – | – | – | – | 1 | – | – | 1 | – | – | – | – | – | – |
| 620 | Portugal | Y | Portugal | gov.pt | PT | 16 | – | 1 | – | – | 1 | 2 | 2 | – | 4 | – | – | – | 1 | 5 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 674 | San Marino | Y | San Marino | sm | EN | 11 | – | – | 1 | – | – | – | 1 | – | 2 | 2 | – | – | – | 5 | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – |
| 688 | Serbia | Y | Serbia | rs | EN | 11 | – | – | – | – | – | – | – | 1 | 3 | 1 | 1 | – | – | 2 | – | 1 | – | – | – | – | – | – | – | 1 | – | – | 2 | – | – | – |
| 705 | Slovenia | Y | Slovenia | si | EN | 15 | – | – | 1 | – | 1 | – | – | 1 | 3 | 1 | 1 | – | – | 7 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 724 | Spain | Y | Spain | gob.es | ES | 19 | – | 1 | 3 | – | 1 | – | – | – | 4 | 1 | – | – | 2 | 8 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 040 | Austria | Y | Austria | gv.at | EN | 15 | – | – | – | – | 1 | – | – | – | 3 | – | – | – | – | 7 | 2 | – | – | – | – | 1 | – | – | – | 1 | – | – | – | 1 | – | – |
| 056 | Belgium | Y | Belgium | belgium.be | FR | 26 | – | 3 | 2 | – | – | – | 1 | – | 5 | – | – | – | – | 10 | – | – | – | 1 | – | – | 2 | – | – | 2 | – | – | – | – | – | 1 |
| 250 | France | Y | France | gouv.fr | FR | 28 | – | 2 | 3 | – | – | 1 | – | – | 5 | – | 1 | – | – | 6 | – | 1 | – | – | – | – | 2 | – | 1 | 3 | – | – | – | – | – | 3 |
| 276 | Germany | Y | Germany | bund.de | EN | 16 | – | – | – | – | – | 1 | – | – | 3 | 1 | – | – | 1 | 6 | – | – | – | 1 | – | – | 2 | – | 1 | 1 | – | – | – | – | – | – |
| 438 | Liechtenstein | Y | Liechtenstein | li | EN | 5 | – | – | – | – | – | – | – | 1 | 2 | 1 | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 442 | Luxembourg | Y | Luxembourg | lu | FR | 13 | – | – | 1 | – | – | – | 1 | – | 2 | 2 | – | – | – | 7 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 492 | Monaco | Y | Monaco | mc | FR | 5 | – | – | – | – | – | – | – | – | 2 | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | 2 | – | – | – | – | – | – |
| 528 | Netherlands (Kingdom of the) | Y | Netherlands | government.nl | EN | 7 | – | – | – | – | – | – | – | – | 2 | – | – | – | 1 | 1 | – | – | – | 1 | – | – | 1 | – | – | – | – | – | – | – | – | 1 |
| 756 | Switzerland | Y | Switzerland | admin.ch | EN | 7 | – | – | 1 | 1 | – | – | – | – | 2 | – | – | – | – | 1 | – | – | – | – | – | – | 1 | – | – | – | – | – | – | 1 | – | – |
| 036 | Australia | Y | Australia | gov.au | EN | 23 | – | – | – | 1 | 1 | 4 | – | 1 | 2 | – | – | – | – | 1 | 3 | 1 | – | 1 | – | – | 2 | – | – | – | – | – | – | 5 | – | 2 |
| 162 | Christmas Island | – | Christmas Island | cx | EN | 0 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 166 | Cocos (Keeling) Islands | – | Cocos (Keeling) Islands | cc | EN | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 334 | Heard Island and McDonald Islands | – | Heard Island and McDonald Islands | hm | EN | 1 | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 554 | New Zealand | Y | New Zealand | govt.nz | EN | 20 | – | – | – | 1 | – | 2 | 4 | 1 | 2 | – | – | – | – | 2 | 3 | – | – | – | – | – | 1 | – | – | – | – | – | – | 2 | – | 2 |
| 574 | Norfolk Island | – | Norfolk Island | nf | EN | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 242 | Fiji | Y | Fiji | fj | EN | 8 | – | – | – | – | – | 2 | – | – | 4 | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 540 | New Caledonia | – | New Caledonia | nc | FR | 4 | – | – | – | – | 2 | – | – | – | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 598 | Papua New Guinea | Y | Papua New Guinea | pg | EN | 13 | – | – | – | 1 | – | 5 | – | – | 2 | – | – | – | – | 2 | – | – | – | – | – | – | 2 | – | – | – | – | – | – | – | – | 1 |
| 090 | Solomon Islands | Y | Solomon Islands | sb | EN | 9 | – | – | – | – | – | – | – | – | 3 | 1 | – | – | – | 4 | – | – | – | – | – | – | 1 | – | – | – | – | – | 1 | – | – | – |
| 548 | Vanuatu | Y | Vanuatu | vu | EN | 14 | – | 2 | – | – | – | 2 | – | – | 3 | – | – | – | – | 2 | 1 | – | – | – | 3 | – | 1 | – | – | – | – | – | – | – | – | – |
| 316 | Guam | – | Guam | guam.gov | EN | 4 | – | 1 | – | 1 | – | – | – | – | 1 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – |
| 296 | Kiribati | Y | Kiribati | ki | EN | 15 | – | – | – | – | 1 | 3 | – | – | 3 | 2 | – | – | – | 4 | – | – | – | – | 1 | – | – | – | – | 1 | 1 | – | – | – | – | – |
| 584 | Marshall Islands | Y | Marshall Islands | mh | EN | 8 | – | – | – | – | – | – | – | – | 3 | 1 | – | – | – | 2 | – | 1 | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – |
| 583 | Micronesia (Federated States of) | Y | Micronesia | fm | EN | 9 | – | – | – | – | – | – | – | – | 4 | 1 | – | – | – | 4 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 520 | Naoero | Y | Nauru | nr | EN | 6 | – | 1 | – | – | 1 | – | – | – | 2 | 1 | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 580 | Northern Mariana Islands | – | Northern Mariana Islands | mp | EN | 5 | – | 1 | – | – | – | – | – | – | 1 | 1 | – | – | – | – | – | – | – | 2 | – | – | – | – | – | – | – | – | – | – | – | – |
| 585 | Palau | Y | Palau | pw | EN | 8 | – | – | – | – | – | 2 | – | – | 3 | 1 | – | – | – | 2 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 581 | United States Minor Outlying Islands | – | United States Minor Outlying Islands | um | EN | 3 | – | – | – | – | – | – | – | – | – | 2 | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 016 | American Samoa | – | American Samoa | as | EN | 3 | – | – | – | – | – | – | – | – | 1 | 1 | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 184 | Cook Islands | – | Cook Islands | ck | EN | 14 | – | 1 | – | – | 1 | – | – | – | 3 | 2 | – | – | – | 4 | 1 | – | – | – | 2 | – | – | – | – | 1 | – | – | – | – | – | – |
| 258 | French Polynesia | – | French Polynesia | pf | FR | 4 | – | – | – | – | – | – | – | – | 3 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – | – | – | – | – | – |
| 570 | Niue | – | Niue | nu | EN | 8 | – | 1 | – | – | – | – | – | – | 2 | 1 | – | – | – | 3 | – | – | – | – | – | – | – | – | – | 1 | 1 | – | – | – | – | – |
| 612 | Pitcairn | – | Pitcairn | pn | EN | 4 | – | – | – | – | – | – | – | – | 1 | 1 | – | – | – | 1 | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – |
| 882 | Samoa | Y | Samoa | ws | EN | 14 | – | – | – | – | 1 | 1 | 1 | – | 3 | 1 | – | – | – | 4 | 1 | – | – | 1 | – | – | – | – | – | – | 1 | – | – | – | – | – |
| 772 | Tokelau | – | Tokelau | tk | EN | 7 | – | 1 | – | – | – | – | – | – | 1 | 1 | – | – | – | 3 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – |
| 776 | Tonga | Y | Tonga | to | EN | 11 | – | – | – | – | – | – | – | – | 3 | 2 | – | 1 | – | 4 | 1 | – | – | – | – | – | – | – | – | – | 1 | – | – | – | – | – |
| 798 | Tuvalu | Y | Tuvalu | tv | EN | 8 | – | – | – | – | – | – | – | – | 2 | 1 | – | – | – | 4 | 1 | – | – | – | – | – | – | – | 1 | – | – | – | – | – | – | – |
| 876 | Wallis and Futuna Islands | – | Wallis and Futuna Islands | wf | FR | 2 | – | – | – | – | – | – | – | – | 1 | 1 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |

Shared and duplicate references by search area and discipline

- CX D24 → CT-166-42DBFF1B37
- CA D04 → WK-20261212-04-1
- CA D09 → WK-20261212-09-1
- LK D07 → CT-144-AED52BAC69
- JE D28 → CT-832-8C7399102B
- AU D08 → WK-20261212-08-1
- DZ D14 → CT-012-7487E6B3EB
- EG D14 → CT-818-ABEE7F2915
- EG D21 → CT-818-E84EAD76C2
- LY D14 → CT-434-9D04BA39AD
- MA D14 → CT-504-B22FDD0FB7
- SD D14 → CT-729-9093B7F7DA
- TN D14 → CT-788-6B95DADB1B
- KM D14 → CT-174-FACDC9A307
- DJ D14 → CT-262-633DAA0D8A
- ER D14 → CT-232-A35A519D3C
- ET D14 → CT-231-7705333D84
- KE D14 → CT-404-13DD81640E
- MG D14 → CT-450-0A4D5F535E
- MW D14 → CT-454-49AC1858BA
- MU D14 → CT-480-EE7553415F
- MZ D14 → CT-508-8528D177A2
- RW D14 → CT-646-5A5E99115F
- SO D14 → CT-706-474FD72EB6
- SS D14 → CT-728-729E21B079
- SS D21 → CT-728-E3C0A77361
- ZM D14 → CT-894-6D277D1390
- ZW D14 → CT-716-6682575D8E
- AO D14 → CT-024-6E790F23FD
- CM D14 → CT-120-CF2CC1BD04
- CF D14 → CT-140-1AEE6A44ED
- CG D14 → CT-178-738778A414
- CD D14 → CT-180-9B272A7B91
- GQ D14 → CT-226-75D7667C23
- GA D14 → CT-266-FE8BC78B4E
- ST D14 → CT-678-139DEBC6C4
- SZ D14 → CT-748-0EC42AEEA8
- LS D14 → CT-426-C2295A0688
- NA D14 → CT-516-638DB8CAAC
- ZA D14 → CT-710-6CAE2B583E
- BJ D14 → CT-204-E61D2AA89F
- BF D14 → CT-854-19ACA77D1C
- CV D14 → CT-132-E9288D8CAC
- CI D14 → CT-384-C8C88F6C6D
- GM D14 → CT-270-6A85DC1EE4
- GH D14 → CT-288-B4E94B4309
- LR D14 → CT-430-531DFA8CD2
- ML D14 → CT-466-C4EBC7C4FF
- MR D14 → CT-478-67DB300407
- NE D14 → CT-562-093D6C188D
- NG D14 → CT-566-E3F10C1853
- SN D14 → CT-686-08EF0BFC75
- SL D14 → CT-694-B6BD17FDC0
- TG D14 → CT-768-AE58E3B365
- AG D14 → CT-028-7E2B1F053B
- BS D14 → CT-044-CC2AD3E056
- BB D14 → CT-052-B83A8A99B0
- CU D14 → CT-192-AA1AB23562
- DM D14 → CT-212-666854C2A6
- DO D14 → CT-214-E5D40967C3
- GD D14 → CT-308-B181B599F9
- HT D14 → CT-332-D9B35F5869
- JM D14 → CT-388-6686C54C95
- KN D14 → CT-659-72AFF1386E
- LC D14 → CT-662-41A0E2DCB4
- VC D14 → CT-670-DA67748898
- TT D14 → CT-780-5642532BA3
- BZ D14 → CT-084-275CBC7706
- CR D14 → CT-188-AA8F56C22C
- SV D14 → CT-222-EDCBA1584D
- GT D02 → CT-320-9F65358A1A
- GT D14 → CT-320-B6CC79B83A
- HN D02 → CT-340-6916C16041
- MX D14 → CT-484-9797F7ED26
- NI D14 → CT-558-7583B9695C
- PA D14 → CT-591-63CD54DEEF
- AR D14 → CT-032-306435815A
- BO D14 → CT-068-670316FA65
- BR D14 → CT-076-E902C3D3A9
- CL D14 → CT-152-7A07ED3484
- CO D14 → CT-170-4331D14199
- EC D14 → CT-218-386799B024
- GY D14 → CT-328-5BDB04A5CB
- GY D07 → CT-328-161D6D4A93
- PY D14 → CT-600-C058E4FE4B
- PE D14 → CT-604-38B6F45F0C
- SR D14 → CT-740-0721FC1928
- UY D14 → CT-858-F0FF75C371
- VE D14 → CT-862-25E103D326
- CA D14 → CT-124-559B8D2ADD
- US D14 → CT-840-A42AF5B136
- KZ D14 → CT-398-420130537F
- KG D14 → CT-417-6FFB4934AF
- TJ D14 → CT-762-6663F61ABE
- TM D14 → CT-795-983A1ABC84
- UZ D14 → CT-860-C0969382A6
- CN D14 → CT-156-FF84E34EA3
- HK D07 → CT-344-2167296B43
- KP D14 → CT-408-B5957F8E0B
- JP D14 → CT-392-631E6BF0A5
- MN D14 → CT-496-21692A233C
- KR D14 → CT-410-F196BEACB4
- BN D14 → CT-096-33C283C231
- KH D14 → CT-116-C8E9371846
- ID D14 → CT-360-D6BC26A851
- MY D14 → CT-458-632AA4C7DE
- MM D14 → CT-104-4203077029
- PH D14 → CT-608-4F43C285F3
- SG D14 → CT-702-210B183F21
- TH D14 → CT-764-3F683D97C1
- TL D14 → CT-626-D588303289
- VN D14 → CT-704-9AD500CCEF
- AF D14 → CT-004-2F17F914AF
- BD D14 → CT-050-ED78CD77F5
- BT D14 → CT-064-F72DAAFADB
- IN D14 → CT-356-8E55263827
- MV D14 → CT-462-F4C16F977B
- NP D14 → CT-524-866F083900
- PK D14 → CT-586-4BDCD97322
- LK D14 → CT-144-15E3675557
- AM D14 → CT-051-1BD5CEE4C3
- AZ D14 → CT-031-97C0761587
- BH D14 → CT-048-5BBE58AA77
- CY D14 → CT-196-3475E058F6
- GE D14 → CT-268-538AE2377C
- IQ D14 → CT-368-693935382E
- IL D14 → CT-376-FAEE345E42
- JO D14 → CT-400-2298F6EF68
- KW D14 → CT-414-7FD3B273FB
- LB D14 → CT-422-00E949D157
- OM D14 → CT-512-0ED9F51CDC
- QA D14 → CT-634-6CC5BEB30A
- TR D14 → CT-792-1DD98C86B6
- AE D14 → CT-784-6F21A3B5F0
- YE D14 → CT-887-0FB765663B
- BY D14 → CT-112-30F9D9E2CF
- BG D14 → CT-100-E942569398
- HU D14 → CT-348-D314FED140
- PL D14 → CT-616-606150EC3D
- MD D14 → CT-498-A3AFFD6D27
- UA D14 → CT-804-7E90EBC03D
- DK D14 → CT-208-4F60F3C6E2
- EE D14 → CT-233-4ABE0B3C0A
- IS D14 → CT-352-9A1C4F04D2
- IE D14 → CT-372-907A5F8314
- LV D14 → CT-428-5EEA7472CF
- LT D14 → CT-440-CA372854F2
- NO D14 → CT-578-1855DAC458
- SE D14 → CT-752-B2523E06BD
- GB D14 → CT-826-3EA9D55B4B
- AL D14 → CT-008-3881042EBF
- AD D14 → CT-020-08BD7DAC08
- BA D14 → CT-070-D857C5E054
- HR D14 → CT-191-C1EC8D1C61
- GR D14 → CT-300-88DF5DAAC4
- MT D14 → CT-470-0BCD20B322
- ME D14 → CT-499-3ABF03327A
- MK D14 → CT-807-8CB85EE1A2
- PT D14 → CT-620-1FC832169C
- SM D14 → CT-674-CFA40E7400
- RS D14 → CT-688-0B37987219
- SI D14 → CT-705-F646C6B6A3
- ES D14 → CT-724-C10B994F4A
- AT D14 → CT-040-8BE4DD9D5C
- BE D14 → CT-056-35167F4342
- DE D14 → CT-276-B2477D4978
- LU D14 → CT-442-694F65A324
- SB D14 → CT-090-9EA91B11E9
- KI D14 → CT-296-6976377F2B
- FM D14 → CT-583-3AF7C59814
- CK D14 → CT-184-DBDFE54265
- NU D14 → CT-570-E1C33C165F
- TO D14 → CT-776-5B89ACC318
- TV D14 → CT-798-691F1982D1

### 2026-12-12-W01 supporting evidence

PR #1430 preserves the initial 4a27277 discovery snapshot. Nine workflows passed for the original prospective merge 8479df1b0c28a832f881d7f2270f54c24581b87d. Development advanced to 89f1961441347bbc9a68bb3786779815b930d9d9 via PR #1429, so automatic merge stopped. The register stayed at 420 addresses. Refreshed the review candidate without altering the 43 additions. Require current checks, separate merge authority and readback.

Marc requested an immediate run after Charter adoption. Active Monday 09:00 Central schedule retained, next due 14 December. Screened all 30 disciplines, searched each and revisited the preceding 35 linked destinations. Per-row references resolve to exact routes, publishers, dates, jurisdictions and source-specific limitations in the endpoint register. Each new address counts once. Three new destinations extend existing IDs. Forty new IDs. No existing URL removed, superseded, changed or newly classified unavailable. New addresses await governed merge at submission and remain unqualified following merge.

UN M49 overview returned 248 distinct area codes across the five regions. UN membership FAQ provided the 193-state baseline when direct UN member directory retrieval failed. Directory-level scope with selected national and local research, not separate authority searches in every country. Public-source review covered current advisories, historical studies, exercises, forecasts and contrary checks. Follow up on transboundary supply disruption, accessibility of alerts, AI incident verification and coverage gaps in local-language sources. Recheck expiring advisories against future plans and issuers across applicable Charter horizons. No protected schedule or assignment accessed.

Reviewed the expansion queue, available handoff and recent development changes including the Level 1A service update and research workspace topics. Searches included accessibility, service continuity and order terminology. Private inquiries, restricted case files and a complete internal corpus were not inspected. Carry unresolved topics and national coverage forward. Existing inaccessible pages require recheck, not a disappearance finding. New direct routes for the UN operations map, ABN Lookup, EEA viewer and Canadian rail reports had retrieval barriers. FCA register returned a loading error. Used accessible alternatives. OECD default filters redirect dynamically. Keep its stable path. The UNDP product page is public, underlying staff data excluded. No login or field queries.

| Discipline searched | Existing routes revisited | New IDs or extended IDs | Added | Changed | Superseded | Unavailable | Pending at submission | Exact primary search | Gap and next check |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Protective intelligence | IR-20261212-01 | WK-20261212-01-1 | 1 | 0 | 0 | 0 | 1 | `site:publicsafety.gc.ca prevention targeted violence community prevention Canada research evaluation` | NTAC retrieval blocked. Compare prevention outcomes with independent local evaluations. |
| Geopolitical intelligence | IR-20261212-02, IR-20261212-31 | WK-20261212-02-1, GEO-001, GEO-002 | 3 | 0 | 0 | 0 | 3 | `site:peacekeeping.un.org current peacekeeping operations missions map` |  Compare indicators with national releases. Staff dashboard access excluded. |
| Civil unrest and labor disruption | IR-20261212-03 | WK-20261212-03-1, WK-20261212-03-2 | 2 | 0 | 0 | 0 | 2 | `site:ilo.org strikes lockouts statistics ILOSTAT work stoppages` |  Compare survey definitions with union and operator records. |
| Criminal intelligence | LAW-015 | WK-20261212-04-1 | 1 | 0 | 0 | 0 | 1 | `site:statcan.gc.ca police reported crime canada 2025 crime severity index` |  Compare reporting patterns with victimization surveys. |
| Corporate intelligence | IR-20261212-05 | WK-20261212-05-1 | 1 | 0 | 0 | 0 | 1 | `site:abr.business.gov.au ABN lookup Australian business register` |  Validate registration scope against company filings. |
| Investigative research | IR-20261212-06, IR-20261212-33 | WK-20261212-06-1 | 1 | 0 | 0 | 0 | 1 | `site:register.fca.org.uk financial services register check authorised firms` |  Verify permissions and final decisions with the regulator. |
| Financial intelligence | IR-20261212-07 | WK-20261212-07-1 | 1 | 0 | 0 | 0 | 1 | `site:adb.org sanctions list debarred firms public sanctions` |  Check dates, identity and program scope. Public listings only. |
| Diplomatic intelligence | IR-20261212-08 | WK-20261212-08-1 | 1 | 0 | 0 | 0 | 1 | `site:dfat.gov.au protocol guidelines diplomatic missions Australia handbook` | UN manual retrieval blocked. Confirm current host requirements with official mission instructions. |
| Travel intelligence | IR-20261212-09, IR-20261212-32 | WK-20261212-09-1, WK-20261212-09-2 | 2 | 0 | 0 | 0 | 2 | `site:travel.gc.ca travel advice advisories destinations` | CBP interactive. Compare nationality-specific guidance with destination rules. |
| Maritime intelligence | IR-20261212-10 | WK-20261212-10-1, WK-20261212-10-2 | 2 | 0 | 0 | 0 | 2 | `site:portauthoritynsw.com.au port notices marine notices Sydney navigation` | PortWatch interactive. Historical snapshot. Check for reissued and repealed notices. |
| Rail transportation | IR-20261212-11 | WK-20261212-11-1 | 1 | 0 | 0 | 0 | 1 | `site:networkrail.co.uk travel planned engineering works disruption passengers` |  Resolve dated passenger disruption through the train operator. |
| Infrastructure resilience | IR-20261212-12 | WK-20261212-12-1 | 1 | 0 | 0 | 0 | 1 | `site:worldbank.org lifelines resilient infrastructure opportunity report` |  Compare study assumptions with newer service reliability measures. |
| Environmental intelligence | IR-20261212-13 | WK-20261212-13-1 | 1 | 0 | 0 | 0 | 1 | `site:eea.europa.eu European Air Quality Index live map` | AirNow interactive. Compare local environmental agencies and station timestamps. |
| Public health intelligence | IR-20261212-14 | WK-20261212-14-1 | 1 | 0 | 0 | 0 | 1 | `site:africacdc.org weekly event based surveillance report outbreaks Africa` |  Use subsequent national notices to check revisions and closure. |
| Emergency management | IR-20261212-15 | WK-20261212-15-1, WK-20261212-15-2, WK-20261212-15-3, WK-20261212-15-4 | 4 | 0 | 0 | 0 | 4 | `site:civildefence.govt.nz current emergencies alerts New Zealand` |  Confirm regional instructions with local civil defence. |
| Internet and communications | IR-20261212-16 | WK-20261212-16-1 | 1 | 0 | 0 | 0 | 1 | `site:ioda.inetintel.cc.gatech.edu internet outage detection analysis countries` |  Compare aggregate signals with operator reports. Avoid attribution from a single measure. |
| Supply chain intelligence | IR-20261212-17 | WK-20261212-17-1 | 1 | 0 | 0 | 0 | 1 | `site:newyorkfed.org global supply chain pressure index data` | USDA retrieval blocked. Compare with realized freight times and revisions. |
| Food and water security | IR-20261212-18 | WK-20261212-18-1 | 1 | 0 | 0 | 0 | 1 | `site:recalls-rappels.canada.ca food recalls Canada alerts` |  Verify affected lots and amended recalls with the issuer. |
| Facility intelligence | IR-20261212-19 | WK-20261212-19-1 | 1 | 0 | 0 | 0 | 1 | `site:nyc.gov buildings DOB building information system records permits inspections` |  Check resolved violations and current status. No private address queries. |
| Event intelligence | IR-20261212-20, IR-20261212-35 | WK-20261212-20-1, WK-20261212-20-2 | 2 | 0 | 0 | 0 | 2 | `site:hse.gov.uk event safety managing events guidance` |  Compare venue obligations with local authority requirements. |
| Reputation intelligence | IR-20261212-21 | WK-20261212-21-1 | 1 | 0 | 0 | 0 | 1 | `site:who.int infodemic management toolkit social listening ethical guidance` |  Use aggregate public narratives only. Check original statements and corrections. |
| Media verification | IR-20261212-22 | WK-20261212-22-1 | 1 | 0 | 0 | 0 | 1 | `site:verificationhandbook.com verification handbook digital content verification journalists` |  Secondary method lead. Verify originals, dates and provenance. |
| Legal and regulatory intelligence | LAW-010 | WK-20261212-23-1 | 1 | 0 | 0 | 0 | 1 | `site:legislation.gov.au Federal Register of Legislation Australia latest laws` |  Check commencement, amendments and repeals. |
| Community intelligence | IR-20261212-24 | WK-20261212-24-1 | 1 | 0 | 0 | 0 | 1 | `site:abs.gov.au census QuickStats community profiles Australia` |  Check reference period and geographic comparability. |
| Weather and climate | IR-20261212-25 | WK-20261212-25-1 | 1 | 0 | 0 | 0 | 1 | `site:climate.copernicus.eu monthly climate bulletins` |  Cross-check anomalies against local station data. |
| Insurance and loss intelligence | IR-20261212-26 | WK-20261212-26-1 | 1 | 0 | 0 | 0 | 1 | `site:eiopa.europa.eu insurance protection gap natural catastrophes dashboard` |  Check definitions against regulator and insurer data. |
| Human factors | IR-20261212-27 | WK-20261212-27-1, MET-018 | 2 | 0 | 0 | 0 | 2 | `site:hse.gov.uk human factors fatigue shift work guidance` |  Compare with current sector rules and working patterns. |
| Business continuity | MET-012 | WK-20261212-28-1, WK-20261212-28-2, WK-20261212-28-3 | 3 | 0 | 0 | 0 | 3 | `site:gov.uk business continuity management toolkit business continuity planning` | Ready.gov template blocked. Check later continuity publications and exercise evidence. |
| Historical incident intelligence | HUM-009, MET-007 | WK-20261212-29-1, WK-20261212-29-2 | 2 | 0 | 0 | 0 | 2 | `site:tsb.gc.ca investigations reports transportation safety board Canada investigation reports` | IFRC interface unreadable. Check final reports and the scope of findings. |
| Emerging technology | IR-20261212-30 | WK-20261212-30-1 | 1 | 0 | 0 | 0 | 1 | `site:oecd.ai AI incidents monitor database` |  Machine summaries are leads only. Check primary sources and corrections. |

Supplemental queries and alternate routes follow. Source-specific direct opens are recorded by ID above.

- `site:un.org member states alphabetical list 193 members`
- `site:ons.gov.uk labour disputes working days lost time series UK`
- `site:eiopa.europa.eu tools dashboard insurance protection gap natural catastrophes -filetype:pdf`
- `site:tsb.gc.ca completed investigations rail reports -filetype:pdf`
- `site:developer.mozilla.org accessibility keyboard navigation web applications`
- `site:dev.wix.com eCommerce order totals tax price summary order`
- `site:imo.org port facilitation maritime single window port calls`
- `site:un.org peacekeeping missions peace operations where we operate`
- `site:africacdc.org epidemic intelligence weekly reports publications Africa`
- `site:eea.europa.eu air quality index europe air quality viewer`
- `site:abr.gov.au ABN Lookup public business register`
- `site:undp.org conflict prevention data global risk dashboard crisis`
- `site:eiopa.europa.eu dashboard natural catastrophe insurance protection gap tools data insurance protection gap dashboard -pdf`
- `site:gov.br defesa civil alertas desastres Brasil alertas`
- `site:sanews.gov.za OR site:gov.za south africa disaster management national disaster management centre weather warnings`
- `site:asean.org OR site:ahacentre.org disaster monitoring response weekly disaster update ASEAN`
- `site:reliefweb.int humanitarian access Latin America Caribbean situation report regional overview OCHA`
- `site:un.org M49 countries areas standard country area codes CSV UNSD`
- `site:atsb.gov.au investigations final reports safety investigations search`
- `site:gov.uk rail accident investigation branch reports railway accident reports database`
- `site:internethealthreport.org OR site:ioda.inetintel.cc.gatech.edu IODA methodology internet outages signals data sources`
- `site:gov.uk research business continuity exercise guidance planning exercise lessons identified`
- `site:gov.uk aviation travel disrupted flights UK CAA passenger advice`
- `site:who.int mass gatherings after action review guidance`
- `site:un.org UN member states list alphabetical countries library`
- `site:fca.org.uk firm checker authorisation financial services register`

### 2026-12-07-W01 supporting evidence

- **Source and clock.** Scheduled 7 December 2026 at 09:00 CST. Started 11:32 CST. Discovery snapshot recorded at 2026-12-07 17:34:18 UTC. Eight governed startup records were checked at `601c0d0a221ae248dfd82206b2aa2ba6bfc48b3b`, including exact handoff blob `18be980b4822e48468524e0f313b529ea6243092`. The 30 November weekly merge had 319 addresses. Subsequent separately recorded intake raised this run's opening inventory to 330 addresses across 302 stable IDs.
- **Search boundary.** Global UN Member State and M49 directories plus regional publisher coverage were used as the country/area baseline. Direct national or subnational sampling included Australia, Chile and South Africa. Routes screened covered hazard and forecast information, geospatial datasets, health preparedness, telecommunications and cyber governance, legal navigation, payments and financial inclusion, logistics, food security and document accessibility. Linked data, PDFs and archive routes were screened at navigation level where surfaced. No complete country-by-country or file-by-file census, full private work-stream review or full-original review is claimed.
- **Queries.** `UN Member States UN M49 national statistical offices UN Statistics Division country profiles directory`; `global geospatial data UN OCHA humanitarian data exchange common operational datasets country borders official`; `WMO global alerts CAP official ECMWF open data forecast documentation global`; `WHO emergency preparedness national capacities SPAR dashboard WHO IHR public`; `site:nist.gov PDF accessibility reading order tagged PDF section 508 W3C PDF technique reading order`; `site:section508.gov testing pdf reading order official accessibility`; `site:worldbank.org logistics performance index 2025 2026 trade connectivity official`; `site:itu.int public emergency telecommunications national emergency telecommunication plans national official`; `site:un.org global country area directory UN Member States official directory`; `site:worldbank.org World Bank Global Findex 2025 payment access data download official`; `site:itu.int global cybersecurity index 2024 country official governance maturity`; `site:fao.org GIEWS country briefs food security global official`; `site:gov.za disaster management national centre provincial disaster management official`; `site:senapred.cl alertas regiones SENAPRED official`; `site:bom.gov.au warnings state territory official Australia`; `site:legislation.gov.uk civil contingencies act official legislation emergency planning`. The exact retained landing-page routes and source-specific limits are in the endpoint register.
- **Work-triggered topics.** Reviewed the member-neutral expansion queue and recent governed handoff and changes. Public topic labels included report reading order, assessment QA, service and payment dependency, continuity and approval evidence. These labels are research leads. The inquiry and protected-work review was limited to accessible governed material.
- **Disposition.** Eleven new addresses in eleven stable IDs, zero existing addresses changed, zero superseded and zero registered addresses newly classified unavailable. The governing count at entry was 330. On merge the candidate list contains 341 unique addresses across 313 stable IDs, with zero pending source-list merge for this event. Source qualification remains pending. ITU publication routes showed inconsistent access or empty extraction, and WHO score detail required interactive retrieval. No general publisher unavailability was inferred. The existing UN M49 and World Bank LPI methodology routes were not duplicated. The PR retains the actual check and merge receipt.
- **Next proof.** Follow decision-relevant originals and country routes, then verify source definitions, access, rates and reuse before substantive reliance or automation. Check current base, actual CI checkout, scope, exact merge tree and count before reporting completion.

### 2026-11-30-W01 supporting evidence

- **Source and clock.** Scheduled 30 November 2026 at 09:00 CST. Actual start 14:52 CST from the automation trigger. Discovery snapshot captured at 2026-11-30 20:55:17 UTC. Governed base `3cce9b88001269a882b92a7d468383b0569dc0a6`. Eight startup records were obtained from the governed branch, including the handoff verified by exact Git blob identity. The 23 November weekly closeout recorded 222 addresses. Subsequent work-triggered updates raised the opening inventory to 312 across 284 first-occurrence stable IDs.
- **Search boundary.** UN membership and M49 were the organizing baseline. Worldwide coverage was at directory and publisher level, using the UN M49 methodology, UNDRR Sendai focal-point directory and global datasets, with Africa, the Americas, Asia, Europe and Oceania reached through those directories. Individual jurisdictions, subnational bodies, feeds, linked PDFs, XLSX, images, presentations and archives were not all reviewed. Private work and inaccessible systems were outside this pass. The repository handoff, work-triggered queue and changes since the preceding weekly closeout were screened for member-neutral leads.
- **Queries and routes.** `site:undrr.org Sendai Framework Monitor country data national platform disaster risk reduction`; `site:itu.int ITU DataHub country indicators connectivity official`; `site:oecd.org regulatory policy evaluation ex post review OECD official`; `site:who.int ICOPE integrated care older people handbook 2025 caregivers official`; `site:unstats.un.org m49 UN member states country area site:un.org geographical regions`; `site:public.wmo.int state global climate official report 2025 WMO`; `site:worldbank.org global energy progress SDG7 tracking official data`; `site:itu.int OR site:datahub.itu.int ITU DataHub country digital indicators country dashboard`; `site:worldbank.org Worldwide Bureaucracy Indicators public sector workforce data methodology country dashboard`; `site:undrr.org MCR2030 dashboard local governments resilience official`; `site:usgs.gov Landsat Collection 2 global surface water data official mapping`; `site:learn.microsoft.com Azure Container Apps naming rules managed identities Microsoft Graph delta query throttling`. Direct public opens checked the retained routes, Sendai directory, ITU DataHub and an English UN member-state URL variant.
- **New-work topics.** Family caregiving and community coordination, review stopping and external comparative methods, integrated reporting, white-paper learning, risk and infrastructure dependencies, cloud identity, and source-recovery evidence. These public labels guide discovery only. Comparative and national alternatives remain relevant before reliance. Directory inclusion, self-reporting and vendor documentation cannot establish an operational outcome.
- **Weekly disposition.** Seven addresses were added, with zero changed, superseded, classified unavailable or pending list merge. The Sendai route was already listed. ITU DataHub and an English UN member-state URL variant returned HTTP 403 during retrieval. Those observations are route-specific. GitHub reported nine successful workflows for [PR #1340](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1340) at head `d1adddd9da9efba7f0f104cced1323ad51bc8cbc`. Exact merge readback matched the four reviewed blobs and verified 319 unique addresses across 291 stable endpoint IDs. The seven additions remain Unvetted Candidate.
- **Subsequent intake reconciliation (1 December 2026).** [PR #1353](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1353) added 11 work-triggered addresses. [PR #1356](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1356) corrected checkout evidence and one interview rights-note field, with zero added or changed addresses. Readback at `1662a2efb8e9ceb13d8c0e25015c503673aa85ab` verified 330 unique addresses across 302 stable endpoint IDs and preserved all weekly endpoint rows. The later intake and metadata correction are separate from the weekly figures. The recorded correction to the earlier checkout claim continues to govern how that CI evidence may be used.
- **Next proof.** Continue country and subnational sampling, candidate deduplication and exact-edition, rights, rate and corroboration checks before automation, reuse or consequential reliance. The largest document was amended locally against the verified original to preserve history. The native requirements generator was used for version coverage.

### 2026-11-23-W01 supporting evidence

- **Authoritative startup:** read the current Charter, Decision Register, Current Handoff, Approved Artifacts, startup protocol, OSINT Sources Library, Global Endpoint Register and this log from `development/salcapa-platform` at exact head `44521a45d19669d1470e2f796f789d98dc0ea02b`. Reconciliation confirmed 201 unique addresses when the later clinic/outpatient endpoint section is included; the 126 figure covers only the core worldwide tables and is not the full register total.
- **Jurisdiction/source-family boundary:** the UN Member State and UN M49 baseline was screened at worldwide directory and data/API level through health, humanitarian and economic sources, then through official governance, internal-control, audit-quality, security-assessment, exercise-evaluation, plain-language and evaluation-method sources. This run does not claim individual review of every country page, subpage, file or all 201 existing addresses.
- **Exact query and directory routes:** `HDX HAPI official API documentation`; `WHO World Health Data Hub API indicators official`; `IMF official API documentation SDMX`; `World Bank Indicators API documentation official`; `site:whitehouse.gov OMB Circular A-123 2026`; `site:gao.gov Green Book 2025`; `site:gao.gov Yellow Book quality management FAQ`; `site:justice.gov Evaluation of Corporate Compliance Programs`; `NIST SP 800-53A Rev 5 official`; `GAO data reliability guide`; `FEMA HSEEP official`; `federal plain language guide official`; `UK Magenta Book evaluation official`; `OECD DAC evaluation criteria official`; and direct opens of WHO terms, Digital.gov, OECD and the named official landing pages.
- **Work-triggered topics:** reviewed new governed work since the prior weekly run at member-neutral level: research before assessment, eight substantive plus terminal editorial passes, comprehension/presentation, lessons and prevention, integrated operational/legal/financial review, document editorial/format treatment, 24-hour delivery, review history, evidence reliability, evaluation design and corrective-action proof. Topic inference guided discovery only and did not establish a Protected Member fact, finding, risk rating, legal conclusion or authority to act.
- **Candidate disposition:** 21 new public HTTPS addresses in 13 stable endpoint records are proposed: WHO/HDX health-humanitarian data (5), OMB/GAO/DOJ governance and review (6), IMF/World Bank data documentation (2), and NIST/GAO/FEMA/GSA/HM Treasury/OECD methods (8). All merged automatically under SAL-D140 after eight successful repository workflows and remain Unvetted Candidate pending separate human source qualification.
- **Sampled status and access evidence:** the named official landing pages responded through permitted public retrieval. The former PlainLanguage.gov guidelines route redirected to the current Digital.gov guide and only the canonical destination was added. The UNEG document route returned HTTP 403 and was recorded as an access barrier, not added or classified globally unavailable. WHO identifies attribution, anti-reidentification and modification/discontinuation conditions; IMF beta tooling and HDX HAPI use conditions require qualification. No sampled registered endpoint was classified unavailable.
- **Access and collection boundary:** no paid access, credential, API execution, binary download, active reconnaissance, person query, automated crawl, Protected Member disclosure or access-control bypass occurred. Search results and pages are leads, not substantive source qualification.
- **Unresolved queue and next proof:** qualify exact terms, rights, rate and automation conditions, inspect decision-relevant linked national originals, preserve publisher/version/jurisdiction limits and continue bounded country-level discovery.

### 2026-11-16-W01 supporting evidence

- **Authoritative startup:** read the current Charter, Decision Register, Current Handoff, Approved Artifacts, startup protocol, OSINT Sources Library, Global Endpoint Register and this log from `development/salcapa-platform`. The authoritative register contained 98 endpoint records and 113 unique addresses. No production, connector, credential, Protected Member record or deployment was changed.
- **Jurisdiction/source-family boundary:** the UN Member State and UN M49 baseline was screened at global-directory level through worldwide alert/feed, humanitarian risk, official statistics, displacement, digital-system change tracking, accessibility and methodology routes. This run does not claim that every national page, subpage, linked file or all 113 existing addresses were individually tested.
- **Exact query and directory routes:** `site:gdacs.org official API RSS alerts disaster global`; `site:reliefweb.int OR site:api.reliefweb.int official API humanitarian countries disasters`; `site:ec.europa.eu OR site:drmkc.jrc.ec.europa.eu INFORM Risk Index official global countries data API`; `site:learn.microsoft.com Microsoft Graph SharePoint list item delta change tracking versions official`; `site:w3.org/TR official WCAG 2.2 accessibility standard`; `site:access-board.gov ICT standards Section 508 official electronic documents accessibility`; `site:unstats.un.org SDG API official global indicator database countries`; `site:unhcr.org OR site:popstats.unhcr.org official refugee data finder API countries`; plus direct status opens for WMO, USGS, WHO, UN Data Commons, GDELT, GDACS, INFORM, UNSD and UNHCR.
- **Work-triggered topics:** reviewed new governed work since the prior run at member-neutral level, including Microsoft 365 metadata consistency and remediation/recovery design, document appearance, accessibility, federal-style treatment, editorial clarity, and continuing assessment/source-collection holds. Topic inference guided discovery only and did not establish a Member fact, finding, risk rating, root cause or authority to act.
- **Candidate disposition:** 13 new public HTTPS addresses in seven stable endpoint records are proposed: GDACS alerts/feed/API guidance (3), INFORM and results/data (2), UNSD SDG API (1), UNHCR Refugee Data Portal/API/base (3), Microsoft Graph delta guidance (2), W3C WCAG 2.2 (1), and U.S. Access Board ICT standards (1). One existing GDELT address is proposed as changed to its observed canonical non-`www` redirect. All 13 addresses merged automatically under SAL-D140 after six successful checks and are now authoritative register entries; each remains `Unvetted Candidate` pending separate source qualification.
- **Sampled status evidence:** WMO Register, USGS earthquake feeds, WHO Disease Outbreak News, UN Data Commons, GDELT data, GDACS alerts/feed reference, INFORM, UNSD SDG API and UNHCR portal entry points responded through permitted public retrieval. UN Data Commons remained JavaScript-dependent. GDELT redirected to its non-`www` canonical address. No sampled endpoint was classified unavailable.
- **Access and collection boundary:** no paid access, credentials, API execution, binary download, active reconnaissance, person query, automated crawl, Protected Member disclosure or access-control bypass occurred. Search results and pages are leads, not substantive source qualification.
- **Unresolved queue and next proof:** qualify exact terms, rights, rate and automation conditions; inspect linked country/national originals and dated datasets only when decision-relevant; verify API versions and national-cloud limits; preserve accessibility-version/applicability distinctions; continue bounded country-level discovery and qualify exact rights, terms, rates, API versions and applicability before any collection automation or substantive reliance.

### 2026-11-09-W01 supporting evidence

- **Authoritative startup:** read the current Charter, Decision Register, Current Handoff, Approved Artifacts, startup protocol, OSINT Sources Library, Global Endpoint Register and this log from `development/salcapa-platform`. The exact source head was `3f089616b8c7736cbf4d0add2964d33afb9f05b9`. The deployed Level 1A state and other release state remain as recorded in the authoritative handoff; this run changed no production, connector, credential, Member record or deployment.
- **Jurisdiction boundary:** the 193 UN Member States, the two observer States where represented, and UN M49 countries/areas were screened at the global-directory level. The run did not assert that every country page, subpage or file was individually reviewed. Routes included WMO alerting-authority country records; UNDRR global loss/data systems; WHO global/regional outbreak routes; ITU Member State strategies; UNODC country data; FATF global-network jurisdiction reports; IMF country financial-system assessments; World Bank economy/governance profiles; UN System Data Commons; and IAEA country-information directories.
- **Exact query and directory routes:** `site:un.org OR site:worldbank.org official global country profiles open data portal directory API 2026 disaster risk governance`; `site:wmo.int official alerting authorities register CAP feeds global countries`; `site:usgs.gov global earthquake feeds API official OR site:noaa.gov global hazard datasets feeds`; `site:undrr.org official disaster loss database country profiles API 2026`; `site:data.un.org official UN System Data Commons 2026 statistics countries`; `site:who.int official disease outbreak news RSS API global 2026`; `site:itu.int official national cybersecurity strategies repository countries 2026`; `site:unodc.org official global data portal crime trafficking corruption countries API`; `site:pcisecuritystandards.org official PCI DSS document library standards 2026`; `site:openid.net official OpenID Connect specifications discovery certification security best current practice`; `site:nist.gov digital identity guidelines SP 800-63 revision 4 official 2025`; `site:stripe.com/docs live test mode API keys webhooks security official documentation`; `site:fatf-gafi.org official mutual evaluations country reports jurisdictions 2026`; `site:imf.org official financial sector assessment country reports data 2026`; `site:worldbank.org official Worldwide Governance Indicators 2026 data`; and `site:iaea.org official country nuclear safety profiles emergency preparedness database`.
- **Work-triggered topics:** reviewed new governed work since the 2 November baseline at the member-neutral level: research-capture/print-legibility standards, aligned Federal report footers, Knowledge Library consideration and receipts, Level 1A buyer/staff pilot evidence, live/test payment separation, payment-security controls and customer OIDC. The payment and OIDC topics produced Stripe, PCI SSC, NIST and OpenID candidates. No Protected Member name, answer, file, private location, vulnerability, relationship, credential or Salus-confidential value was submitted to a public service.
- **Governed disposition:** 20 unique public HTTPS addresses in 17 stable endpoint records were proposed: WMO Register/RSS/Atom (3), USGS feeds (1), UNDRR APIs/DELTA (2), WHO outbreak page/API documentation (2), ITU strategies (1), NIST digital identity (1), OpenID specifications (1), Stripe keys (1), PCI SSC library (1), UNODC data (1), FATF evaluations (1), IMF FSAP (1), World Bank WGI/ESG (2), UN Data Commons (1), and IAEA country information (1). Marc approved PR #1183 at exact reconciled head `2adf2cdaa4c0d38e9fc18b93ab17e75b6ccd8f4f` after five passing checks; squash merge `d72db13b3fa11f3a716fd8bf381eb67f2fbf0ebd` made the 20 addresses authoritative. Governed-branch readback confirmed 98 endpoint records and 113 unique addresses. All source content and derivatives remain `Unvetted Candidate` until qualified.
- **Access and link evidence:** 18 HTML/Markdown entry points opened at the HTTP/content layer. The WMO page directly exposed the RSS and Atom addresses; the browser extractor declined their XML content type, so feed contents were not reviewed. No paywall, credential or paid query was used; no binary was downloaded; no active reconnaissance, person query, automated crawl or prohibited bypass occurred.
- **Unresolved queue and next proof:** qualify terms, license, rate and automation conditions before collection; follow country-specific WMO CAP feeds and authority records only when relevant; verify national originals and effective dates for ITU, FATF and IAEA links; assess WHO API stability and write-method exposure before any integration; inspect exact PCI/NIST/OpenID versions for applicable Level 1A controls; and continue the next weekly and work-triggered discovery cycle under the same governed review and exact-head merge controls.

## 11 December 2026 — Work-triggered satellite imagery links

Four direct viewer addresses identified from a member-neutral public request for free, current satellite imagery. Recorded against governed base `75666c417293b984bbe2926a535056a0d2a6a2ec`. Copernicus MET-003 and NASA FIRMS HAZ-010 retain their existing IDs and routes. NASA Worldview MET-026 and NOAA GOES HAZ-019 are distinct viewer records. The scope is public navigation for environmental and hazard context. No place-specific URL, account, API execution, download or image qualification was used. The proposed register count is 345 unique addresses across 315 IDs, up from 341 across 313. Four newly indexed addresses, zero changed, superseded or classified unavailable. The governed PR carries exact checks and merge readback.

## 11 December 2026 — Work-triggered official notices and protective research links

Member-neutral follow-up on public post verification, official mission and travel notices, treaty context, flood and community exposure, facility records and documented incident lessons. Governed base `065bbff6f9d1a2b3deb2279213c0ad8b4a73834a`. Reviewed publisher entry points, verified the CAROL address through NTSB guidance when interactive content did not extract, and used the State Department finder after an alternate embassy directory returned a retrieval error. The existing CDC CERC pointer and Treaty Collection record were extended in scope; related Library entries were updated. Nine new addresses yield a candidate total of 354 across 323 IDs, with zero prior addresses changed, superseded or classified unavailable. All additions remain Unvetted Candidate. The governed PR holds checks and merge evidence.

## 11 December 2026 — Work-triggered operational source expansion

Member-neutral direct-link discovery across aviation and airport status, electricity and regional reliability, mobile carrier coverage, hospital and clinic capability, and law-enforcement jurisdiction. Governed base `d49328a8f03f71699a60622d53439717c52fc1bb`. Checked FAA, NOAA, EIA, NERC, IEA, FCC, carrier, CMS, ACS, Texas DSHS and HHSC, UCA, USAGov, NYPD and the National 911 Program entry points. Verified the FCC map route through FCC documentation when direct automated retrieval did not render, and retained the interactive limitation for other dashboards. No external research included a private address. Prior records for FAA, EIA and IEA were extended. Candidate register: 375 unique addresses across 343 stable IDs, with 21 newly indexed and no replaced, superseded or newly unavailable routes. Exact disposition on the governed PR. All additions remain Unvetted Candidate.

## 12 December 2026 — Work-triggered research across 30 disciplines

Base c3f73ebf63a28c0e21b4ef8478556c13f98fa4ec. PR #1425 merged after nine workflows passed. Its tested tree and five file identities matched. Recount confirms 385 destinations. The earlier 353 figure included a provenance reference to MET-015. There are 352 distinct linked endpoint IDs. Preserve the redirect history.

Screened selected global, US, UK, EU, Canadian and local publisher routes in the 30 named research areas. Exact routes are the 30 IR-20261212 entries and five additions to LAW-015, LAW-010, MET-012, HUM-009 and MET-007. Updated the corresponding Library families and added resilience and insurance families. Added 35 unique destinations for 420 across 382 linked IDs. No prior address changed, superseded or classified unavailable. All 35 await qualification. No weekly sweep or exhaustive jurisdiction review.

The Content Credentials and www.211.org aliases resolved to C2PA and 211.org. Direct retrieval failed for the indexed NTAC guide, UN manual, USDA estimates and Ready.gov template. PortWatch, AirNow, IFRC learning and CBP returned no readable page body. Chicago presented access terms. Recheck originals, scope, versions, access and local alternatives before reliance. Continue country and subnational resolution in the weekly queue. No new connector, access, operational authority or qualification.

## 12 December 2026 — Work-triggered live-disruption and local services source links

Public source navigation for road closures, transit disruptions, local emergency notifications, open shelters and cooling centers, and drinking-water advisories. Pinned governed base `eb2d5ca4f9fcb71fe0b2c3f6ad88bb9d3cf777f2`. FHWA and FTA are locator directories; Vermont and FEMA app routes encountered retrieval barriers and were not added. Checked publisher alternatives, direct operator destinations and interactive limitations. The MTA planned-changes alias redirects to the retained alerts route. The update extends four existing Library entries and adds ten unique addresses to the endpoint register. Candidate total 385 across 353 stable IDs, with no prior address removed, replaced, superseded or newly classified unavailable. Exact check and merge evidence is retained with the PR. All additions remain Unvetted Candidate.

## Work-triggered topic-expansion queue

For every new white paper, customer inquiry, Protection Advisor Part 1, consented Part 2, assessment and other material explicit or inferred topic, record candidate addresses here until they are reconciled into a governed register update. Use member-neutral topic labels and never place Protected Member or Salus-confidential detail in this shared ledger.

| Work trigger and date | Member-neutral topic labels | Source families and routes screened | Candidate addresses | Duplicates | Access barriers / unresolved proof | Register candidate or disposition |
|---|---|---|---:|---:|---|---|
| Weekly run 23 November 2026 | assessment research; review history; operational/legal/financial review; evidence reliability; evaluation design; editorial clarity; health/humanitarian/economic data | WHO, HDX, IMF, World Bank, OMB, GAO, DOJ, NIST, FEMA, GSA, HM Treasury and OECD official routes | 21 | 0 | UNEG document route HTTP 403; IMF/HDX API conditions need qualification | Merged in PR #1306 as HUM-014, LAW-017–020, ECO-016–017 and MET-020–025; qualification remains pending |

No SAL-D124 work-triggered candidate address is pending at this baseline.

## Clinic topic expansion 16 November 2026

Discovery base `412764b94c260a7fdea1713c641d0e9d6af57e45`; task-triggered two-pass clinic/outpatient research and supplemental CERC/NIST-method review. Marc explicitly approved the public pull request and checked merge. [PR #1286](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1286) passed eight executed candidate jobs at exact head `a375c713dcd0271641c9b9fa7e8c26febd84e076`, with two operational jobs skipped by pull-request design. Expected-head-protected squash merge `19de3329e098f2e0b6290fae6bf70913a9e63b2e` completed at 19:53:54 UTC. Connector and independent git readback matched the checked files and register blob `97464560ab2a56122857665f8d97a321caaa5e3c`.

Verified totals: **198 unique endpoint-table addresses in 177 records; 72 added, zero changed, zero superseded, zero classified unavailable by the bounded review, and zero pending register merge for this update.** All additions remain **Unvetted Candidate**. Existing IDs and addresses are preserved. Only public healthcare/safety/continuity links and Salus service descriptions are retained. Original-review portions, contrary evidence, access barriers, rights and where-used links remain in the separate research capture. Navigation retention does not establish full Library consideration, source qualification, completed white-paper research, human publication approval or deployed capability; no private packet, Protected Member record, source body, Word paper or operational collection was included.

Final address-to-reviewed-page reconciliation added five already reviewed Salus service/sector pages omitted from the initial capture list: travel operations, large event operations, search and rescue, mass care, and healthcare/EMS. No new clinical or service-availability claim results from this capture correction.

Three additional official FEMA taxonomy addresses support a retrospective five-mission-area/32-capability coverage check: two bodies reviewed and one original route returning HTTP 403, with competent alternatives recovered. This supplemental addition raises the register from 198 to 201 unique addresses and 177 to 180 endpoint records; all remain Unvetted Candidate. The unavailable route is retained with its limitation. One existing FDA document format is corrected from landing page to PDF without changing its address or evidentiary status. These are research-accounting corrections, not new white-paper findings or operational capability ratings.

## Work-triggered crisis communications source indexing - 23 November 2026

This is a bounded work-triggered indexing pass, not another weekly worldwide discovery run. Base: `113da541d238fb27a77f164c8644d4ff22e06c4e`. Prior governed count: 222 unique table addresses. The exact retained public-pointer capture contains 35 addresses: six already indexed and 29 new unique addresses proposed here, for a candidate total of 251. No existing address is changed, superseded, removed or newly classified unavailable. No current availability recheck or qualification is implied. DOI/SAGE aliases are two destinations for one work, not independent corroboration.

All new entries remain Unvetted Candidate. Source-specific selected reading, historical editions, inaccessible routes and paid full-text limits remain explicit. This candidate does not claim complete family/country/source coverage, legal applicability, operational performance or completion of the planning assurance gates. No source bodies, restricted task records or Protected Member details are copied. SAL-D140 permits routine allowlisted merge only after complete successful required checks and conflict-free current-base review. Proposed counts are not authoritative until verified merge/readback. Keep the separately approved Charter head unchanged. Current development already conflicts with that older policy candidate because the integrated assessment amendment arrived independently. Resolve that policy collision in a separate unapproved candidate; this routine list update adopts no policy and does not extend the older approval.

## Verified closeout of planning source indexing - 23 November 2026

PR #1313 merged under SAL-D140 from exact head `b3e5f221506904d52260b87e588175d69a1ddc83` as `3703037302787dfc497aa16c0620eee994c4836c`. All 27 premerge checks completed: 17 success and 10 expected protected-action skips. The base was freshly confirmed as `113da541d238fb27a77f164c8644d4ff22e06c4e`; only the three allowlisted records and mechanically generated authority coverage changed. Fresh merged-source readback equals the checked endpoint-register Git blob `6ddbff4b9e6e4880880604c3eb7ea68ded0bf2dc`.

The governed register now contains **251 unique canonical addresses**, **29 added**, **0 changed**, **0 superseded**, **0 newly classified unavailable**, **0 additions pending merge** for this bounded pass, in 223 endpoint-data rows. The established GDELT www/non-www alias is counted once; DOI/SAGE routes are two addresses for one source work. All 29 additions remain **Unvetted Candidate**. The capture's other six pointers were already indexed. This is verified indexing, not a worldwide census, complete content review, rights/source qualification or completed planning assurance. No Library execution, reader/hold change, Protected Member population, method adoption, runtime deployment or external release follows. Original planning PR #1308 remains unchanged and unmerged; current authority conflicts and remaining gates are separate.

## 23 November 2026 work-triggered family caregiving source maintenance

Prepared from governed commit `57e90ff13a65f5e3ef7c5f3462ca55da6925144c`. Reconciled 47 distinct public addresses from the retained two-pass family caregiving research and final bibliography against the entire endpoint-table boundary. 12 addresses were already present; 35 new candidate pointers were added, taking the unique endpoint-table address count from 251 to 286. Existing content and IDs are preserved. Dispositions: 35 added, 0 changed, 0 superseded, 0 removed as unavailable. Prior timed-out, blocked and excerpt-only review limits remain attached; no successful new fetch is implied.

Source families: federal aging and caregiver support, emergency preparedness, disability access, clinical-device safety, medication continuity, fire and carbon monoxide, consumer fraud and identity misuse, stalking/abuse, travel, mobility, family financial authority, qualified service descriptions and aviation-security research attribution. Search routes are the retained original task research, additional-risk second pass, service-method crosswalk and final primary-source refinement. This is a work-triggered retention update, not a new worldwide weekly discovery run, a full Library review, human source qualification or paper release. All entries remain Unvetted Candidate. The candidate PR and exact-head checks must pass before the update is described as governed/merged; no private research packet, observations, household records, report binary, operational setting or source body is included.

## 23 November 2026 family caregiving source readback and later discoveries

The earlier 35-address update was merged in PR #1317 as `a9420938b9d753856f909f0134bd552c519cb4e3` after all eight PR workflows passed at exact head `c9dae1d4c7fb51f66f70e131ac06adfb82487e32`. Independent governed readback confirmed 286 unique endpoint-table addresses, all 47 original research addresses and all 30 original bibliography addresses. Dispositions were 35 added, 0 changed, 0 superseded, 0 removed as unavailable and 0 original additions pending merge. All additions remain Unvetted Candidate.

Later retained work supplied 56 unique public routes, including the revised 37-reference bibliography and selected scholarly/contrary leads. 26 new routes are added in this follow-up from exact governed base `a9420938b9d753856f909f0134bd552c519cb4e3`, giving 312 unique endpoint-table addresses. Existing records/IDs and source limits remain intact. This is a work-triggered pointer reconciliation, not a fresh weekly worldwide run or evidence of original full-content review, source qualification, completed Library consideration or white-paper release. The follow-up remains a merge candidate until exact-head checks and governed readback pass.

## Work-triggered communications original-source intake — 30 November 2026

Current governed base `49bb5838e385a1fc86247536972e5daffb95f283`. Reconciled12 distinct public source routes from bounded original-source and reporting-guidance review: 11 new canonical addresses and1 already indexed. Candidate endpoint-table count 319to330;0existing addresses changed,0superseded,0removed or classified globally unavailable. Full current endpoint-table boundary and the established GDELT alias rule were used;article DOI/PubMed identify one work,not two independent studies. Existing stable IDs,rows and source limitations are preserved.

Search routes: retained primary-source trail from an internal thought-leader compendium;official IEEE interview;NCBI/PubMed original-article/abstract and correction discovery;official Illinois DCFS reporting page/manual/brochure;Illinois General Assembly statutory/rule discovery. IEEE interview body and DCFS resource/brochure text were read;PubMed abstract and selected official search excerpts were read. DOI fulltext returned403 and direct statutory/rule routes502. Current DCFS manual link still returns September2020edition. No full book,article,correction,statute,rule or all linked works was reviewed. The link/edition limits remain pending;no current-law or case-specific conclusion is made.

This is a work-triggered candidate-pointer update,not a weekly worldwide discovery run,a research-complete package or source qualification. No source bodies,private work identifiers,Member facts,reports,credentials,paid access,API execution,reader setting or operational record are included. All additions remain Unvetted Candidate after merge. SAL-D140 standing authority permits only the allowlisted checked/conflict-free merge;all required checks,current-base/scope checks and exact merge/readback remain prerequisites. 11additions are pending merge until actual checked promotion/readback. Charter and report promotion/issue remain separately gated.

## Verified communications source-intake readback — 30 November 2026

PR #1353 approved head `3f0791cfb44686bf63b700a286787955b03ae1fd` merged as `c722288559d73b838056ced377bf7f3bfda230ab`. Reported workflow statuses completed successfully, with24terminal statuses comprising14success and10expected protected-action skips. However,the1December checkout audit found job [142390259906](https://github.com/Salus-Solutions-LLC/salus-thira-command/actions/runs/46573541108/job/142390259906) actually tested merge `5f6384d3336dff2bbc5f2e2dce0ad4954f8bd0b8` on base `49bb5838e385a1fc86247536972e5daffb95f283`,not the later prospective merge `3480eef3498c7cb4f65577472148407ea7e55974` on base `10ba814538dd4d4cf2221035a2c0a219426d2164`. Therefore,the earlier claim that those checks established current combined-tree acceptance is withdrawn. The API prospective merge and actual merge share tree `429ab8533124135d949c356bfec2f03361cc2ba5`,but that equality does not prove it was the checked tree. No protected recovery/search job was started.

Independent GitHub and exact Gitblob/native-registry readback verified330unique canonical endpoint-table addresses:11added,0existing addresses changed,0superseded,0removed or classified globally unavailable,and0additionspendingmerge for this event. All11additions remain Unvetted Candidate. Existing rows and IDs were preserved;the DOI/PubMed records are routes to one work. Source-index acceptance is not source qualification,Charter promotion,report issue or runtime acceptance.

Readback also found one stale rights-note label in endpoint `PLAN-AA00B40394FE`:the interview reading scope was current,but the note still described the earlier access failure. This maintenance candidate changes only that note to pointer/analyst-scope and no-reuse/qualification limits. It adds0addresses,changes0addresses and corrects1metadata field. Earlier failure and reading evidence remain in history;no new content reading,source body,license decision or source qualification is claimed. This metadata correction remains a candidate until its own required checks,merge and readback complete.

## Checkout-evidence correction — 1 December 2026

Reopening a PR and observing new successful runs does not prove those runs checked the latest combined source. A laterPR1356run likewise checked the older merge `56dfb0489554fa0d6e773c71dc4f7963d8ca1cef` despite newer displayed base metadata. The bounded descendant `e3034809093331709d5f42f791d64f27762c27cb` incorporates approved base `34ff12387f626fa85eee9972a98ffc1a4323650f`;its package/PostgreSQL job checkout independently identifies merge `f5709fb32ec782280df038b1bd8beb280388e09d` of that exact head and base. This is a bounded checkout observation,not retroactive approval of earlier checks or acceptance of all current jobs.

Retain the original statuses,merge identities and independent330address readback as separate evidence. Reopen affected current-base assurance claims;require actual checkout identities,all required terminal checks,current-base review,checked merge and exact readback for the corrected payload. This correction adds no source content and grants no source qualification,policy,report,access or runtime authority.
