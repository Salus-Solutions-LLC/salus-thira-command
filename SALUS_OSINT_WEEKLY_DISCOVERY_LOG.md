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
| `2026-12-12-W04` | On demand 12 December 2026, 20:36–20:51 CST | 8b28576f0f4099e3e374fe2e9e880a0c89e96537 | Local authority and language searches for all 3762 remaining cells | 9311 on merge | 2145 | 0 | 0 | 0 | 2145 at submission, zero list additions pending upon verified merge | See W04 PR checks and readback | 2723 remain without specific leads. Human review outstanding. |
| `2026-12-12-W03` | On demand 12 December 2026, 11:37–11:57 CST | 8348dcf5e3ce00e9b350fd905219693cfd015fe5 | W02 gaps across 248 areas and 30 disciplines | 7166 on merge | 3789 | 0 | 0 | 0 | 3789 at submission, zero list additions pending upon verified merge | See W03 PR checks and readback | 3762 specific leads still needed. All unvetted. |
| `2026-12-12-W02` | On demand 12 December 2026, 10:49–11:06 CST discovery. | `0dea3b03dd6b4ebccfc5ab2409514bb8460b754b` | 248 areas × 30 disciplines. Grouped queries and publisher directories. | 3377 on merge | 2914 | 0 | 0 | 0 | 2914 at submission, zero upon verified merge | See PR for current checks, head and receipt. | Partial coverage. See matrix below. |
| `2026-12-12-W01` | On demand 12 December, 10:26–10:30 CST discovery. Monday schedule unchanged. | `4a272775fdcdc3d5becf7ee7b2fe7a98f5e87b1e` | 30 disciplines, UN directories and selected regional and national authorities. | 420 opening, 463 on merge | 43 | 0 | 0 | 0 | 43 at submission, zero upon verified merge | See matching PR for checks and exact readback. | All additions remain Unvetted Candidate. |
| `2026-12-07-W01` | Scheduled 7 December 2026 09:00 CST. Started 11:32 CST. Discovery snapshot 2026-12-07 17:34:18 UTC. | `601c0d0a221ae248dfd82206b2aa2ba6bfc48b3b` | Global directories, selected national and regional routes, and member-neutral topic searches. | 341 effective on merge | 11 | 0 | 0 | 0 | 0 after merge | Reviewed candidate against 330 opening addresses; exact repository check and merge receipt on governed PR. | Scope and access limits below. All eleven remain Unvetted Candidate. |
| `2026-11-30-W01` | Scheduled 30 November 2026 09:00 CST. Started 14:52 CST. Discovery snapshot 2026-11-30 20:55:17 UTC. | `3cce9b88001269a882b92a7d468383b0569dc0a6` | Worldwide directory-level and member-neutral topic searches. See evidence below. | 319 at weekly merge | 7 | 0 | 0 | 0 | 0 | [PR #1340](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1340), merged 30 November 2026 at 15:03 CST as `f0e4605b2d5dac87e9f681020f7a704dc800bfd9`. Exact merge readback verified 291 stable endpoint IDs. See the supporting evidence for subsequent intake. | ITU DataHub and an alternate UN route returned HTTP 403. Coverage and qualification remain bounded. |
| `2026-11-23-W01` | Scheduled 23 November 2026 09:00; actual discovery 08:59–09:05 CST; governed completion 09:14 CST | `44521a45d19669d1470e2f796f789d98dc0ea02b` | UN Member State and UN M49 baseline screened at worldwide directory/API level plus new-work governance, review, evaluation, evidence-quality and editorial-method routes; details below. | 222 | 21 | 0 | 0 | 0 | 0 | [PR #1306](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1306); all eight repository workflows passed at exact head `17305ca9c0631c06d484ab89d20decb7fb49ab0d`; SAL-D140 automatic squash merge `33709568436d413a0a24f3192d397df832db74c7`; governed readback confirmed 194 first-occurrence endpoint records and 222 unique addresses. | No sampled endpoint was classified unavailable. All 21 new addresses are authoritative register entries but remain Unvetted Candidate pending separate human source qualification. Country-level expansion, terms/rate qualification and full availability testing remain bounded follow-up. |
| `2026-11-16-W01` | Scheduled 16 November 2026 09:00; actual discovery 10:21–10:42 CST; governed completion 11:06 CST | `4803f00e1dc44aecacc6c511a67f3d0cd868d29b` | UN Member State and UN M49 baseline screened through global alert/feed, humanitarian-risk, official-statistics, displacement, Microsoft 365 change-tracking, accessibility and new-work topic routes; details below. | 126 | 13 | 1 | 0 | 0 | 0 | [PR #1275](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1275); all six checks passed at head `292ffc22400b9467cba3def309313238cef0aa38`; SAL-D140 automatic squash merge `a8ff1fa5343706ba46de278e399520d022a8b772`; readback confirmed 105 endpoint records and 126 unique addresses. | GDELT data address changed from `www` to canonical non-`www`; no sampled endpoint was unavailable. All 13 new addresses are authoritative register entries but remain `Unvetted Candidate` pending separate source qualification. Country-level originals, exact API/rights/rate qualification and complete availability testing remain bounded follow-up. |
| `2026-11-09-W01` | Scheduled 9 November 2026 09:00; actual discovery 10:21–10:55 CST | `3f089616b8c7736cbf4d0add2964d33afb9f05b9` | UN Member State and UN M49 baseline screened through worldwide authority/data directories; hazard/alert/feed, health, cyber/digital, law/governance, finance/economy, research/method and work-triggered payment/OIDC routes; details below. | 93 | 0 | 0 | 0 | 0 | 20 | [PR #1183](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1183); 98 endpoint rows/IDs, 113 candidate-state unique addresses, table checks and `git diff --check` passed; repository checks pending. | Candidate merge would raise the total to 113. WMO XML feeds were confirmed from the register but not parsed by the browser extractor; UN Data Commons and some IAEA content require JavaScript or may require sign-in. Country-level linked artifacts remain a bounded follow-up queue. |

### Local authority discovery W04

W04 searched all 3,762 remaining combinations in 248 countries and areas. These span 29 disciplines. D09 Travel intelligence already had mapped leads throughout. 1,039 combinations gained a specific lead, including 1,038 with a new address and one with an existing entry only. 2,723 still need a specific lead. Overall, 4,717 of 7,440 combinations now have a mapped lead, subject to verification.

2,145 distinct new addresses across 1,346 hosts. On merge the register grows from 7,166 to 9,311 unique addresses and from 7,124 to 9,269 IDs. No previous entry changed, superseded or newly classified unavailable. Includes three additional legal addresses for two previously mapped D23 combinations in Heard Island and McDonald Islands and Pitcairn. These have no effect on the gap count. All new entries remain Unvetted Candidates. PR #1443 is the verified W03 baseline. The weekly schedule is unchanged.

W04 was a public, on-demand follow-up. No private inquiry or engagement material was searched. The first pass submitted 3,762 queries in 1,041 single-area groups of up to four. Search results were pooled within groups. Retried throttled and interrupted groups. Seven groups returned no parsed result on the initial American Samoa domain. An alternate authority search located emergency management and census resources. The 102 supplemental LOCAL searches and 39 DIR searches used municipalities, agencies, local terminology and specialist or international directories. Official and administrative languages were used where possible, including English and regional languages. Coverage of indigenous languages, subnational authorities and documents is incomplete. No inference of absence or inapplicability follows from an empty search.

Screened area and host, title, URL, topic and territory markers. Excluded incidental or sensitive results, ambiguous parameters and repeated editions. Normalized hosts, paths, common tracking parameters and document identifiers. Reused 3 prior matches and 101 repeated matches. Held 33 same-host title matches for edition review. Spot checks of 87 selected routes returned 68 readable responses, 18 access errors and one unreadable page. Withheld these 19 and five additional mismatches. No inference of permanent loss. Search metadata can misclassify a result. Final redirects, content identity, document currency, reuse rights and contradictory accounts need human checks. No automated qualification.

The following ledger records each exact primary query. IDs reflect all retained routes for that combination, including supplementary results. A dash leaves a specific lead outstanding. Preserve the W03 observation years for shared statistical background. A directory link alone does not establish evidence. Continue on the outstanding cells and verify local competence, validity and contrary material before reliance.

| D | Discipline | Searched | Specific lead | Still open |
| --- | --- | --- | --- | --- |
| 1 | Protective intelligence | 187 | 82 | 105 |
| 2 | Geopolitical intelligence | 79 | 28 | 51 |
| 3 | Civil unrest and labor disruption | 141 | 21 | 120 |
| 4 | Criminal intelligence | 158 | 25 | 133 |
| 5 | Corporate intelligence | 176 | 51 | 125 |
| 6 | Investigative research | 104 | 27 | 77 |
| 7 | Financial intelligence | 116 | 21 | 95 |
| 8 | Diplomatic intelligence | 172 | 34 | 138 |
| 9 | Travel intelligence | 0 | 0 | 0 |
| 10 | Maritime intelligence | 79 | 10 | 69 |
| 11 | Rail transportation | 185 | 28 | 157 |
| 12 | Infrastructure resilience | 188 | 57 | 131 |
| 13 | Environmental intelligence | 164 | 47 | 117 |
| 14 | Public health intelligence | 31 | 8 | 23 |
| 15 | Emergency management | 95 | 50 | 45 |
| 16 | Internet and communications | 98 | 37 | 61 |
| 17 | Supply chain intelligence | 40 | 10 | 30 |
| 18 | Food and water security | 54 | 22 | 32 |
| 19 | Facility intelligence | 178 | 77 | 101 |
| 20 | Event intelligence | 220 | 46 | 174 |
| 21 | Reputation intelligence | 172 | 47 | 125 |
| 22 | Media verification | 201 | 49 | 152 |
| 23 | Legal and regulatory intelligence | 94 | 58 | 36 |
| 24 | Community intelligence | 58 | 20 | 38 |
| 25 | Weather and climate | 84 | 22 | 62 |
| 26 | Insurance and loss intelligence | 163 | 14 | 149 |
| 27 | Human factors | 100 | 38 | 62 |
| 28 | Business continuity | 188 | 61 | 127 |
| 29 | Historical incident intelligence | 165 | 29 | 136 |
| 30 | Emerging technology | 72 | 20 | 52 |

#### Supplemental routes

| Route | Area | D | Exact query |
| --- | --- | --- | --- |
| LOCAL1 | ZA | 20 | site:capetown.gov.za event permit public gathering safety |
| LOCAL2 | ZA | 20 | site:durban.gov.za events safety permit |
| LOCAL3 | KE | 20 | site:nairobi.go.ke public events permit |
| LOCAL4 | TZ | 20 | site:darcity.go.tz kibali mkusanyiko |
| LOCAL5 | ZW | 20 | site:hararecity.co.zw public events permission |
| LOCAL6 | GH | 20 | site:ama.gov.gh events permit |
| LOCAL7 | RW | 20 | site:kigalicity.gov.rw events guidelines |
| LOCAL8 | NA | 20 | site:windhoekcc.org.na event permit regulations |
| LOCAL9 | ZM | 20 | site:lcc.gov.zm public events permit |
| LOCAL10 | BW | 20 | site:gov.bw permit public meetings |
| LOCAL11 | MU | 20 | site:mccpl.mu authorisation manifestation publique |
| LOCAL12 | RE | 20 | site:saintdenis.re organiser manifestation autorisation |
| LOCAL13 | MA | 20 | site:casablanca.ma autorisation manifestation |
| LOCAL14 | TN | 20 | site:commune-tunis.gov.tn ترخيص تظاهرة |
| LOCAL15 | AO | 20 | site:luanda.gov.ao licenciamento realização eventos |
| LOCAL16 | BR | 20 | site:prefeitura.sp.gov.br alvará eventos temporários |
| LOCAL17 | BR | 20 | site:rio.rj.gov.br autorização eventos públicos |
| LOCAL18 | EC | 20 | site:quito.gob.ec permiso eventos públicos |
| LOCAL19 | UY | 20 | site:montevideo.gub.uy autorización eventos espacios públicos |
| LOCAL20 | BO | 20 | site:lapaz.bo autorización eventos públicos |
| LOCAL21 | PY | 20 | site:asuncion.gov.py permiso eventos |
| LOCAL22 | CR | 20 | site:msj.go.cr permiso eventos masivos |
| LOCAL23 | PR | 20 | site:sanjuan.pr permisos actividades eventos |
| LOCAL24 | DO | 20 | site:adn.gob.do permisos eventos espacios públicos |
| LOCAL25 | BB | 20 | site:ncc.gov.bb permission events parks |
| LOCAL26 | GB | 20 | site:westminster.gov.uk event planning safety guide |
| LOCAL27 | GB | 20 | site:edinburgh.gov.uk event planning safety |
| LOCAL28 | GB | 20 | site:manchester.gov.uk event safety guidance |
| LOCAL29 | FR | 20 | site:paris.fr organiser événement autorisation espace public |
| LOCAL30 | FR | 20 | site:lyon.fr demande autorisation manifestation |
| LOCAL31 | FR | 20 | site:marseille.fr organisation manifestation sécurité |
| LOCAL32 | ES | 20 | site:madrid.es autorización eventos vía pública |
| LOCAL33 | ES | 20 | site:barcelona.cat llicència activitats extraordinàries |
| LOCAL34 | ES | 20 | site:valencia.es autorización eventos vía pública |
| LOCAL35 | DE | 20 | site:berlin.de Veranstaltung Genehmigung Sicherheit |
| LOCAL36 | DE | 20 | site:hamburg.de Veranstaltung Genehmigung |
| LOCAL37 | DE | 20 | site:muenchen.de Veranstaltung Sicherheitskonzept |
| LOCAL38 | IT | 20 | site:comune.roma.it autorizzazione eventi pubblico spettacolo |
| LOCAL39 | IT | 20 | site:comune.milano.it autorizzazione eventi manifestazioni |
| LOCAL40 | PT | 20 | site:lisboa.pt licenciamento eventos |
| LOCAL41 | PT | 20 | site:porto.pt licenciamento eventos |
| LOCAL42 | NL | 20 | site:amsterdam.nl evenementenvergunning |
| LOCAL43 | NL | 20 | site:rotterdam.nl evenementenvergunning |
| LOCAL44 | BE | 20 | site:bruxelles.be autorisation événement |
| LOCAL45 | BE | 20 | site:antwerpen.be evenement aanvragen vergunning |
| LOCAL46 | CH | 20 | site:stadt-zuerich.ch Bewilligung Veranstaltung |
| LOCAL47 | CH | 20 | site:geneve.ch autorisation manifestation |
| LOCAL48 | IE | 20 | site:dublincity.ie event planning safety |
| LOCAL49 | DK | 20 | site:kk.dk tilladelse arrangement |
| LOCAL50 | NO | 20 | site:oslo.kommune.no arrangement tillatelse |
| LOCAL51 | SE | 20 | site:stockholm.se evenemang tillstånd |
| LOCAL52 | FI | 20 | site:hel.fi tapahtuma lupa |
| LOCAL53 | IS | 20 | site:reykjavik.is viðburðir leyfi |
| LOCAL54 | EE | 20 | site:tallinn.ee avaliku ürituse luba |
| LOCAL55 | LV | 20 | site:riga.lv publisku pasākumu atļauja |
| LOCAL56 | LT | 20 | site:vilnius.lt leidimas renginiui |
| LOCAL57 | CZ | 20 | site:praha.eu pořádání veřejných akcí |
| LOCAL58 | SK | 20 | site:bratislava.sk verejné podujatia povolenie |
| LOCAL59 | HU | 20 | site:budapest.hu rendezvény engedély |
| LOCAL60 | RO | 20 | site:pmb.ro autorizare adunări publice |
| LOCAL61 | BG | 20 | site:sofia.bg разрешение мероприятия |
| LOCAL62 | HR | 20 | site:zagreb.hr javna okupljanja |
| LOCAL63 | SI | 20 | site:ljubljana.si dovoljenje prireditve |
| LOCAL64 | RS | 20 | site:beograd.rs јавни скупови |
| LOCAL65 | GR | 20 | site:cityofathens.gr άδεια εκδηλώσεων |
| LOCAL66 | TR | 20 | site:istanbul.bel.tr etkinlik izin |
| LOCAL67 | CY | 20 | site:nicosia.org.cy άδεια εκδηλώσεων |
| LOCAL68 | IL | 20 | site:tel-aviv.gov.il רישוי אירועים המוניים |
| LOCAL69 | AE | 20 | site:dubai.ae تصريح فعالية |
| LOCAL70 | SA | 20 | site:balady.gov.sa تصريح فعالية |
| LOCAL71 | QA | 20 | site:gov.qa ترخيص الفعاليات |
| LOCAL72 | CN | 20 | site:beijing.gov.cn 大型群众性活动安全许可 |
| LOCAL73 | CN | 20 | site:shanghai.gov.cn 大型群众性活动安全许可 |
| LOCAL74 | JP | 20 | site:metro.tokyo.lg.jp イベント 安全対策 |
| LOCAL75 | JP | 20 | site:city.osaka.lg.jp イベント 開催 安全 |
| LOCAL76 | KR | 20 | site:seoul.go.kr 지역축제 안전관리 |
| LOCAL77 | MY | 20 | site:dbkl.gov.my permit acara |
| LOCAL78 | PH | 20 | site:quezoncity.gov.ph special event permit |
| LOCAL79 | VN | 20 | site:hochiminhcity.gov.vn cấp phép tổ chức sự kiện |
| LOCAL80 | PK | 20 | site:punjab.gov.pk permission public gathering |
| LOCAL81 | IN | 21 | site:gov.in गलत सूचना तथ्य जांच |
| LOCAL82 | IN | 22 | site:gov.in मीडिया साक्षरता |
| LOCAL83 | IN | 1 | site:gov.in महिला हिंसा रोकथाम |
| LOCAL84 | CA | 1 | site:quebec.ca prévention violence |
| LOCAL85 | CA | 22 | site:quebec.ca éducation aux médias |
| LOCAL86 | US | 22 | site:ca.gov media literacy resources |
| LOCAL87 | US | 5 | site:ny.gov business entity database |
| LOCAL88 | CA | 29 | site:ontario.ca emergency management lessons learned |
| LOCAL89 | GB | 29 | site:london.gov.uk flood review lessons learned |
| LOCAL90 | FR | 29 | site:georisques.gouv.fr retour expérience inondations |
| LOCAL91 | DE | 22 | site:bpb.de Medienkompetenz Faktencheck |
| LOCAL92 | ES | 22 | site:incibe.es alfabetización mediática verificación |
| LOCAL93 | KE | 4 | site:go.ke takwimu za uhalifu |
| LOCAL94 | ZA | 20 | site:gov.za geleentheid permit veiligheid |
| LOCAL95 | ZA | 20 | site:gov.za imvume yomcimbi |
| LOCAL96 | KZ | 20 | site:gov.kz бұқаралық іс-шаралар қауіпсіздік |
| LOCAL97 | KG | 20 | site:gov.kg массалык иш-чараларды өткөрүү |
| LOCAL98 | TJ | 20 | site:gov.tj чорабиниҳои оммавӣ |
| LOCAL99 | UZ | 20 | site:gov.uz ommaviy tadbirlar ruxsatnoma |
| LOCAL100 | TM | 20 | site:gov.tm köpçülikleýin çäreler |
| LOCAL101 | GL | 21 | site:naalakkersuisut.gl paasissutissat eqqunngitsut |
| LOCAL102 | FO | 20 | site:torshavn.fo loyvi tiltøk |
| DIR1 | EH | 14 | site:unhcr.org Sahrawi refugee camps public health Algeria health services |
| DIR2 | TD | 23 | Tchad journal officiel lois secrétariat général gouvernement Tchad législation |
| DIR3 | GQ | 23 | Guinea Ecuatorial boletín oficial del estado leyes decretos |
| DIR4 | GW | 16 | Guiné Bissau autoridade reguladora nacional telecomunicações ARN |
| DIR5 | CU | 25 | Cuba INSMET pronóstico del tiempo centro meteorología |
| DIR6 | LC | 18 | Saint Lucia water quality WASCO drinking water authority |
| DIR7 | BV | 13 | Bouvetøya environmental monitoring site:npolar.no monitoring |
| DIR8 | VE | 25 | INAMEH Venezuela meteorología pronóstico del tiempo |
| DIR9 | BM | 2 | Bermuda parliamentary registry election results elections.gov.bm |
| DIR10 | KP | 24 | DPR Korea Census population UNFPA Korea DPR census official report |
| DIR11 | EE | 5 | Eesti e-äriregister juriidilise isiku otsing site:rik.ee |
| DIR12 | EE | 25 | site:ilmateenistus.ee ilmaprognoos Eesti hoiatused |
| DIR13 | EE | 15 | site:rescue.ee kriisiks valmisolek juhend |
| DIR14 | HM | 23 | site:antarctica.gov.au Heard Island McDonald Islands legislation laws regulations |
| DIR15 | MH | 24 | Marshall Islands census report 2021 EPPSO site:spc.int |
| DIR16 | UM | 25 | site:weather.gov Midway Atoll weather Pacific forecast |
| DIR17 | AS | 15 | American Samoa Department Homeland Security emergency management disasters preparedness American Samoa |
| DIR18 | NU | 5 | Niue companies register government Niue companies office official |
| DIR19 | PN | 23 | Pitcairn Islands laws ordinances government legal laws |
| DIR20 | TV | 6 | Tuvalu courts judgments paclii Tuvalu judiciary |
| DIR21 | TD | 5 | Tchad guichet unique création entreprises ANIE registre commerce |
| DIR22 | GQ | 25 | Guinea Ecuatorial meteorología agencia pronóstico tiempo Guinea Ecuatorial |
| DIR23 | GW | 17 | Guiné Bissau estatísticas comércio externo instituto nacional estatística comércio |
| DIR24 | CU | 2 | Cuba elecciones resultados Consejo Electoral Nacional elecciones |
| DIR25 | LC | 19 | Saint Lucia development control authority building permission applications |
| DIR26 | VE | 23 | Venezuela gaceta oficial imprenta nacional gaceta |
| DIR27 | BM | 18 | site:gov.bm drinking water tank management water quality |
| DIR28 | AS | 24 | site:census.gov American Samoa island areas 2020 census |
| DIR29 | NU | 13 | site:sprep.org Niue state of environment report |
| DIR30 | TV | 13 | site:sprep.org Tuvalu state of environment report |
| DIR31 | MH | 23 | site:rmiparliament.org Marshall Islands legislation laws |
| DIR32 | PN | 25 | site:metoffice.gov.uk Pitcairn Islands weather Adamstown |
| DIR33 | EH | 23 | site:un.org Western Sahara documents reports legal status international law |
| DIR34 | EH | 23 | site:icj-cij.org Western Sahara advisory opinion 1975 case |
| DIR35 | UM | 25 | site:weather.gov Midway Atoll climate normals Midway Island NOAA station |
| DIR36 | CU | 25 | site:wmo.int Cuba Instituto de Meteorología Cuba warnings meteorología Cuba |
| DIR37 | VE | 23 | site:loc.gov Venezuela legal gazette Gaceta Oficial laws legislation Venezuela legal guide |
| DIR38 | EH | 23 | site:un.org decolonization Western Sahara non self governing territories list UN Western Sahara |
| DIR39 | UM | 29 | site:fws.gov Midway Atoll seabird restoration storms disaster tsunami recovery Midway Atoll |

#### Primary queries and outcomes

HM D23 supplementary IDs LA-334-6E7D15C815C0 LA-334-3E5B341ACB83

PN D23 supplementary IDs LA-612-E6BCA64B24AB

| Query | Area | D | Exact search | Retained endpoint IDs |
| --- | --- | --- | --- | --- |
| Q0001 | IO | 1 | site:gov.uk British Indian Ocean Territory community violence prevention | – |
| Q0002 | IO | 2 | site:gov.uk British Indian Ocean Territory election results commission | – |
| Q0003 | IO | 3 | site:gov.uk British Indian Ocean Territory labour disputes strikes | – |
| Q0004 | IO | 4 | site:gov.uk British Indian Ocean Territory crime statistics police | – |
| Q0005 | IO | 5 | site:gov.uk British Indian Ocean Territory company registry | – |
| Q0006 | IO | 7 | site:gov.uk British Indian Ocean Territory financial stability report | – |
| Q0007 | IO | 8 | site:gov.uk British Indian Ocean Territory foreign affairs diplomatic protocol | – |
| Q0008 | IO | 11 | site:gov.uk British Indian Ocean Territory railway transport plan | – |
| Q0009 | IO | 12 | site:gov.uk British Indian Ocean Territory infrastructure resilience | – |
| Q0010 | IO | 13 | site:gov.uk British Indian Ocean Territory environment monitoring pollution | – |
| Q0011 | IO | 14 | site:gov.uk British Indian Ocean Territory public health surveillance | – |
| Q0012 | IO | 15 | site:gov.uk British Indian Ocean Territory disaster emergency management | – |
| Q0013 | IO | 16 | site:gov.uk British Indian Ocean Territory telecommunications regulator | – |
| Q0014 | IO | 17 | site:gov.uk British Indian Ocean Territory customs trade statistics | – |
| Q0015 | IO | 19 | site:gov.uk British Indian Ocean Territory building code construction permits | – |
| Q0016 | IO | 20 | site:gov.uk British Indian Ocean Territory event permit public gatherings safety | – |
| Q0017 | IO | 21 | site:gov.uk British Indian Ocean Territory disinformation false information | – |
| Q0018 | IO | 22 | site:gov.uk British Indian Ocean Territory media literacy fact checking | – |
| Q0019 | IO | 24 | site:gov.uk British Indian Ocean Territory population census | – |
| Q0020 | IO | 25 | site:gov.uk British Indian Ocean Territory meteorological climate | LA-086-8A3CC0160534 |
| Q0021 | IO | 26 | site:gov.uk British Indian Ocean Territory disaster risk insurance | – |
| Q0022 | IO | 27 | site:gov.uk British Indian Ocean Territory occupational health safety | – |
| Q0023 | IO | 28 | site:gov.uk British Indian Ocean Territory business continuity plan | – |
| Q0024 | IO | 29 | site:gov.uk British Indian Ocean Territory disaster evaluation lessons learned | – |
| Q0025 | IO | 30 | site:gov.uk British Indian Ocean Territory artificial intelligence strategy | – |
| Q0026 | ER | 1 | site:shabait.com community violence prevention | – |
| Q0027 | ER | 2 | site:shabait.com election results commission | – |
| Q0028 | ER | 4 | site:shabait.com crime statistics police | – |
| Q0029 | ER | 5 | site:shabait.com company registry | – |
| Q0030 | ER | 6 | site:shabait.com court judgments database | – |
| Q0031 | ER | 7 | site:shabait.com financial stability report | – |
| Q0032 | ER | 8 | site:shabait.com foreign affairs diplomatic protocol | – |
| Q0033 | ER | 11 | site:shabait.com railway transport plan | – |
| Q0034 | ER | 12 | site:shabait.com infrastructure resilience | – |
| Q0035 | ER | 13 | site:shabait.com environment monitoring pollution | LA-232-1499E70877F9 |
| Q0036 | ER | 15 | site:shabait.com disaster emergency management | – |
| Q0037 | ER | 19 | site:shabait.com building code construction permits | – |
| Q0038 | ER | 20 | site:shabait.com event permit public gatherings safety | – |
| Q0039 | ER | 21 | site:shabait.com disinformation false information | LA-232-3FB58A89DCF3 LA-232-D65D5597B8E8 |
| Q0040 | ER | 22 | site:shabait.com media literacy fact checking | – |
| Q0041 | ER | 23 | site:shabait.com laws legislation gazette | LA-232-C1F5501BE79F |
| Q0042 | ER | 25 | site:shabait.com meteorological climate | LA-232-6CCE93E7A468 |
| Q0043 | ER | 26 | site:shabait.com disaster risk insurance | – |
| Q0044 | ER | 27 | site:shabait.com occupational health safety | – |
| Q0045 | ER | 28 | site:shabait.com business continuity plan | – |
| Q0046 | KE | 3 | site:go.ke labour disputes strikes | – |
| Q0047 | KE | 4 | site:go.ke crime statistics police | LA-404-56B840082D27 LA-404-0A4F067A3FFE LA-404-AFB30B8B0064 |
| Q0048 | KE | 12 | site:go.ke infrastructure resilience | LA-404-673F1A05869A |
| Q0049 | KE | 13 | site:go.ke environment monitoring pollution | LA-404-2736053EC94D |
| Q0050 | KE | 20 | site:go.ke event permit public gatherings safety | LA-404-35E0B597E21A |
| Q0051 | KE | 23 | site:go.ke laws legislation gazette | LA-404-8067E7A12D6E LA-404-1838EB625B82 LA-404-F906E1061203 LA-404-B4CAB737E268 LA-404-6446FF24A4AD |
| Q0052 | MW | 1 | site:gov.mw community violence prevention | – |
| Q0053 | MW | 3 | site:gov.mw labour disputes strikes | – |
| Q0054 | MW | 4 | site:gov.mw crime statistics police | – |
| Q0055 | MW | 7 | site:gov.mw financial stability report | – |
| Q0056 | MW | 20 | site:gov.mw event permit public gatherings safety | – |
| Q0057 | MW | 21 | site:gov.mw disinformation false information | LA-454-E1C155C5AC8B |
| Q0058 | MW | 22 | site:gov.mw media literacy fact checking | – |
| Q0059 | MW | 23 | site:gov.mw laws legislation gazette | LA-454-7CA8709282CA LA-454-C29B5816A60C |
| Q0060 | MW | 27 | site:gov.mw occupational health safety | LA-454-978D2459D82F LA-454-70E6394CA73F LA-454-88270DE40F6D LA-454-1541C494B1DC |
| Q0061 | MU | 1 | site:govmu.org community violence prevention | – |
| Q0062 | MU | 2 | site:govmu.org election results commission | LA-480-0915DB217786 |
| Q0063 | MU | 4 | site:govmu.org crime statistics police | – |
| Q0064 | MU | 5 | site:govmu.org company registry | LA-480-D6624AAADFAC |
| Q0065 | MU | 7 | site:govmu.org financial stability report | – |
| Q0066 | MU | 8 | site:govmu.org foreign affairs diplomatic protocol | – |
| Q0067 | MU | 11 | site:govmu.org railway transport plan | – |
| Q0068 | MU | 12 | site:govmu.org infrastructure resilience | – |
| Q0069 | MU | 13 | site:govmu.org environment monitoring pollution | LA-480-01BA88D3D689 LA-480-20E249D7917E LA-480-84722780622A |
| Q0070 | MU | 15 | site:govmu.org disaster emergency management | LA-480-A0E21A8E4534 |
| Q0071 | MU | 16 | site:govmu.org telecommunications regulator | – |
| Q0072 | MU | 19 | site:govmu.org building code construction permits | – |
| Q0073 | MU | 20 | site:govmu.org event permit public gatherings safety | – |
| Q0074 | MU | 22 | site:govmu.org media literacy fact checking | – |
| Q0075 | MU | 23 | site:govmu.org laws legislation gazette | LA-480-F661A5779A0D |
| Q0076 | MU | 26 | site:govmu.org disaster risk insurance | – |
| Q0077 | MU | 28 | site:govmu.org business continuity plan | – |
| Q0078 | MU | 29 | site:govmu.org disaster evaluation lessons learned | – |
| Q0079 | RW | 2 | site:gov.rw election results commission | LA-646-5D2100D71106 LA-646-5C49F8AA29F8 |
| Q0080 | RW | 3 | site:gov.rw labour disputes strikes | LA-646-443EC716A0DC |
| Q0081 | RW | 5 | site:gov.rw company registry | – |
| Q0082 | RW | 7 | site:gov.rw financial stability report | – |
| Q0083 | RW | 11 | site:gov.rw railway transport plan | – |
| Q0084 | RW | 12 | site:gov.rw infrastructure resilience | LA-646-C850A9F4E408 |
| Q0085 | RW | 19 | site:gov.rw building code construction permits | LA-646-D95A5E3BD3B0 LA-646-A46CBC213A3D LA-646-EC53C9F84114 |
| Q0086 | RW | 20 | site:gov.rw event permit public gatherings safety | – |
| Q0087 | RW | 22 | site:gov.rw media literacy fact checking | – |
| Q0088 | RW | 27 | site:gov.rw occupational health safety | LA-646-28A4924C89AC LA-646-3D35371BEE49 LA-646-92C242962B0B LA-646-979F14788AB9 |
| Q0089 | SC | 1 | site:gov.sc community violence prevention | – |
| Q0090 | SC | 3 | site:gov.sc labour disputes strikes | LA-690-E88F49682678 |
| Q0091 | SC | 11 | site:gov.sc railway transport plan | – |
| Q0092 | SC | 13 | site:gov.sc environment monitoring pollution | LA-690-88C27FCED122 |
| Q0093 | SC | 19 | site:gov.sc building code construction permits | – |
| Q0094 | SC | 20 | site:gov.sc event permit public gatherings safety | – |
| Q0095 | SC | 21 | site:gov.sc disinformation false information | – |
| Q0096 | SC | 22 | site:gov.sc media literacy fact checking | – |
| Q0097 | SC | 27 | site:gov.sc occupational health safety | LA-690-DE3DB483DF0E |
| Q0098 | SC | 28 | site:gov.sc business continuity plan | – |
| Q0099 | SC | 30 | site:gov.sc artificial intelligence strategy | – |
| Q0100 | SS | 5 | site:gov.ss company registry | LA-728-4548F6462F1B |
| Q0101 | SS | 6 | site:gov.ss court judgments database | – |
| Q0102 | SS | 10 | site:gov.ss maritime port authority | – |
| Q0103 | SS | 11 | site:gov.ss railway transport plan | – |
| Q0104 | SS | 12 | site:gov.ss infrastructure resilience | – |
| Q0105 | SS | 13 | site:gov.ss environment monitoring pollution | – |
| Q0106 | SS | 17 | site:gov.ss customs trade statistics | – |
| Q0107 | SS | 20 | site:gov.ss event permit public gatherings safety | – |
| Q0108 | SS | 28 | site:gov.ss business continuity plan | – |
| Q0109 | SS | 30 | site:gov.ss artificial intelligence strategy | LA-728-E95B61E09674 |
| Q0110 | UG | 1 | site:go.ug community violence prevention | – |
| Q0111 | UG | 3 | site:go.ug labour disputes strikes | – |
| Q0112 | UG | 7 | site:go.ug financial stability report | LA-800-3F61ADD7A8F9 |
| Q0113 | UG | 12 | site:go.ug infrastructure resilience | – |
| Q0114 | UG | 15 | site:go.ug disaster emergency management | LA-800-0DFFAF026250 LA-800-08F495D62E49 |
| Q0115 | UG | 22 | site:go.ug media literacy fact checking | – |
| Q0116 | UG | 24 | site:go.ug population census | LA-800-34B52286DBB4 LA-800-A92498697C8C LA-800-C268D2731004 LA-800-C3FEBDD32E4E LA-800-2109392917AE |
| Q0117 | UG | 26 | site:go.ug disaster risk insurance | – |
| Q0118 | UG | 29 | site:go.ug disaster evaluation lessons learned | LA-800-FBD5CB2DB069 LA-800-C95ECC4AEECE LA-800-3441F865BCCA |
| Q0119 | ZM | 4 | site:gov.zm crime statistics police | – |
| Q0120 | ZM | 5 | site:gov.zm company registry | – |
| Q0121 | ZM | 6 | site:gov.zm court judgments database | – |
| Q0122 | ZM | 7 | site:gov.zm financial stability report | – |
| Q0123 | ZM | 8 | site:gov.zm foreign affairs diplomatic protocol | LA-894-E40634A68CDB |
| Q0124 | ZM | 12 | site:gov.zm infrastructure resilience | – |
| Q0125 | ZM | 13 | site:gov.zm environment monitoring pollution | – |
| Q0126 | ZM | 19 | site:gov.zm building code construction permits | – |
| Q0127 | ZM | 20 | site:gov.zm event permit public gatherings safety | – |
| Q0128 | ZM | 22 | site:gov.zm media literacy fact checking | – |
| Q0129 | ZM | 25 | site:gov.zm meteorological climate | – |
| Q0130 | ZM | 27 | site:gov.zm occupational health safety | LA-894-B65B7E99D380 |
| Q0131 | ZM | 29 | site:gov.zm disaster evaluation lessons learned | – |
| Q0132 | ZW | 2 | site:gov.zw election results commission | – |
| Q0133 | ZW | 4 | site:gov.zw crime statistics police | – |
| Q0134 | ZW | 5 | site:gov.zw company registry | – |
| Q0135 | ZW | 6 | site:gov.zw court judgments database | – |
| Q0136 | ZW | 7 | site:gov.zw financial stability report | LA-716-D3AD843C933A |
| Q0137 | ZW | 11 | site:gov.zw railway transport plan | LA-716-CF6074806CF1 |
| Q0138 | ZW | 12 | site:gov.zw infrastructure resilience | – |
| Q0139 | ZW | 13 | site:gov.zw environment monitoring pollution | – |
| Q0140 | ZW | 16 | site:gov.zw telecommunications regulator | LA-716-619AC7AEFCC1 LA-716-E232865423CF LA-716-C82CC81FDA6B |
| Q0141 | ZW | 19 | site:gov.zw building code construction permits | – |
| Q0142 | ZW | 20 | site:gov.zw event permit public gatherings safety | – |
| Q0143 | ZW | 21 | site:gov.zw disinformation false information | – |
| Q0144 | ZW | 22 | site:gov.zw media literacy fact checking | – |
| Q0145 | ZW | 23 | site:gov.zw laws legislation gazette | LA-716-D9DD20C2BC01 |
| Q0146 | ZW | 25 | site:gov.zw meteorological climate | – |
| Q0147 | ZW | 27 | site:gov.zw occupational health safety | LA-716-A4C6E2F51014 |
| Q0148 | ZW | 28 | site:gov.zw business continuity plan | – |
| Q0149 | BW | 5 | site:gov.bw company registry | – |
| Q0150 | BW | 6 | site:gov.bw court judgments database | – |
| Q0151 | BW | 7 | site:gov.bw financial stability report | LA-072-86507F149B93 |
| Q0152 | BW | 11 | site:gov.bw railway transport plan | – |
| Q0153 | BW | 12 | site:gov.bw infrastructure resilience | – |
| Q0154 | BW | 13 | site:gov.bw environment monitoring pollution | – |
| Q0155 | BW | 16 | site:gov.bw telecommunications regulator | – |
| Q0156 | BW | 19 | site:gov.bw building code construction permits | – |
| Q0157 | BW | 20 | site:gov.bw event permit public gatherings safety | LA-072-D7C27724E2CA LA-072-96A77A22F81A |
| Q0158 | BW | 21 | site:gov.bw disinformation false information | – |
| Q0159 | BW | 25 | site:gov.bw meteorological climate | – |
| Q0160 | BW | 26 | site:gov.bw disaster risk insurance | – |
| Q0161 | BW | 29 | site:gov.bw disaster evaluation lessons learned | – |
| Q0162 | SZ | 1 | site:gov.sz community violence prevention | – |
| Q0163 | SZ | 3 | site:gov.sz labour disputes strikes | – |
| Q0164 | SZ | 4 | site:gov.sz crime statistics police | – |
| Q0165 | SZ | 5 | site:gov.sz company registry | – |
| Q0166 | SZ | 11 | site:gov.sz railway transport plan | – |
| Q0167 | SZ | 12 | site:gov.sz infrastructure resilience | – |
| Q0168 | SZ | 13 | site:gov.sz environment monitoring pollution | – |
| Q0169 | SZ | 15 | site:gov.sz disaster emergency management | LA-748-E39930236660 LA-748-E061334FE682 |
| Q0170 | SZ | 19 | site:gov.sz building code construction permits | – |
| Q0171 | SZ | 20 | site:gov.sz event permit public gatherings safety | – |
| Q0172 | SZ | 22 | site:gov.sz media literacy fact checking | – |
| Q0173 | SZ | 24 | site:gov.sz population census | – |
| Q0174 | SZ | 28 | site:gov.sz business continuity plan | – |
| Q0175 | SZ | 29 | site:gov.sz disaster evaluation lessons learned | – |
| Q0176 | LS | 2 | site:gov.ls election results commission | – |
| Q0177 | LS | 3 | site:gov.ls labour disputes strikes | – |
| Q0178 | LS | 6 | site:gov.ls court judgments database | – |
| Q0179 | LS | 8 | site:gov.ls foreign affairs diplomatic protocol | – |
| Q0180 | LS | 11 | site:gov.ls railway transport plan | LA-426-8383BADA9BDD |
| Q0181 | LS | 12 | site:gov.ls infrastructure resilience | – |
| Q0182 | LS | 13 | site:gov.ls environment monitoring pollution | – |
| Q0183 | LS | 16 | site:gov.ls telecommunications regulator | LA-426-FFE78E46CC5A |
| Q0184 | LS | 20 | site:gov.ls event permit public gatherings safety | – |
| Q0185 | LS | 21 | site:gov.ls disinformation false information | – |
| Q0186 | LS | 28 | site:gov.ls business continuity plan | – |
| Q0187 | LS | 29 | site:gov.ls disaster evaluation lessons learned | – |
| Q0188 | NA | 1 | site:gov.na community violence prevention | – |
| Q0189 | NA | 2 | site:gov.na election results commission | – |
| Q0190 | NA | 4 | site:gov.na crime statistics police | LA-516-617A4F8790EF |
| Q0191 | NA | 5 | site:gov.na company registry | – |
| Q0192 | NA | 6 | site:gov.na court judgments database | – |
| Q0193 | NA | 7 | site:gov.na financial stability report | – |
| Q0194 | NA | 8 | site:gov.na foreign affairs diplomatic protocol | – |
| Q0195 | NA | 10 | site:gov.na maritime port authority | – |
| Q0196 | NA | 11 | site:gov.na railway transport plan | – |
| Q0197 | NA | 12 | site:gov.na infrastructure resilience | – |
| Q0198 | NA | 13 | site:gov.na environment monitoring pollution | – |
| Q0199 | NA | 15 | site:gov.na disaster emergency management | – |
| Q0200 | NA | 16 | site:gov.na telecommunications regulator | – |
| Q0201 | NA | 19 | site:gov.na building code construction permits | – |
| Q0202 | NA | 20 | site:gov.na event permit public gatherings safety | – |
| Q0203 | NA | 21 | site:gov.na disinformation false information | – |
| Q0204 | NA | 22 | site:gov.na media literacy fact checking | – |
| Q0205 | NA | 28 | site:gov.na business continuity plan | – |
| Q0206 | ZA | 3 | site:gov.za labour disputes strikes | LA-710-358C2133E04C LA-710-48014376E5E0 |
| Q0207 | ZA | 5 | site:gov.za company registry | – |
| Q0208 | ZA | 6 | site:gov.za court judgments database | – |
| Q0209 | ZA | 10 | site:gov.za maritime port authority | LA-710-150CA98C49A6 LA-710-242549B2A5BB |
| Q0210 | ZA | 11 | site:gov.za railway transport plan | LA-710-F0608C5876E2 LA-710-437903C48A22 |
| Q0211 | ZA | 13 | site:gov.za environment monitoring pollution | – |
| Q0212 | ZA | 16 | site:gov.za telecommunications regulator | – |
| Q0213 | ZA | 20 | site:gov.za event permit public gatherings safety | LA-710-40C16708682A LA-710-1ADEA562E8FC LA-710-F67B8E0CD7CD LA-710-ECDF6F43FAEC LA-710-0368B43A344D LA-710-6BF80C6F76F3 |
| Q0214 | ZA | 25 | site:gov.za meteorological climate | LA-710-07779C75F99D |
| Q0215 | ZA | 29 | site:gov.za disaster evaluation lessons learned | LA-710-7CD5105DB589 |
| Q0216 | GM | 2 | site:gov.gm election results commission | LA-270-82BBCD88B357 LA-270-A2643416E95D LA-270-44ADDFCE2DC1 LA-270-56B652234D87 LA-270-81DF9A0ADA2E |
| Q0217 | GM | 3 | site:gov.gm labour disputes strikes | – |
| Q0218 | GM | 4 | site:gov.gm crime statistics police | – |
| Q0219 | GM | 7 | site:gov.gm financial stability report | – |
| Q0220 | GM | 11 | site:gov.gm railway transport plan | – |
| Q0221 | GM | 12 | site:gov.gm infrastructure resilience | – |
| Q0222 | GM | 13 | site:gov.gm environment monitoring pollution | – |
| Q0223 | GM | 16 | site:gov.gm telecommunications regulator | LA-270-DD85787AA017 |
| Q0224 | GM | 19 | site:gov.gm building code construction permits | – |
| Q0225 | GM | 20 | site:gov.gm event permit public gatherings safety | – |
| Q0226 | GM | 23 | site:gov.gm laws legislation gazette | LA-270-414C196EF337 LA-270-5024DEBD7A59 LA-270-6F78ACB2EBAF |
| Q0227 | GM | 25 | site:gov.gm meteorological climate | – |
| Q0228 | GM | 27 | site:gov.gm occupational health safety | LA-270-51BE309CE8C7 LA-270-3F0F3633876F |
| Q0229 | GM | 28 | site:gov.gm business continuity plan | – |
| Q0230 | GM | 29 | site:gov.gm disaster evaluation lessons learned | – |
| Q0231 | GH | 4 | site:gov.gh crime statistics police | – |
| Q0232 | GH | 5 | site:gov.gh company registry | – |
| Q0233 | GH | 8 | site:gov.gh foreign affairs diplomatic protocol | – |
| Q0234 | GH | 12 | site:gov.gh infrastructure resilience | – |
| Q0235 | GH | 20 | site:gov.gh event permit public gatherings safety | – |
| Q0236 | GH | 25 | site:gov.gh meteorological climate | LA-288-FDE993D47033 LA-288-899D22B16475 |
| Q0237 | GH | 26 | site:gov.gh disaster risk insurance | – |
| Q0238 | GH | 28 | site:gov.gh business continuity plan | LA-288-E611B37F8691 |
| Q0239 | GH | 29 | site:gov.gh disaster evaluation lessons learned | – |
| Q0240 | LR | 1 | site:gov.lr community violence prevention | – |
| Q0241 | LR | 6 | site:gov.lr court judgments database | – |
| Q0242 | LR | 8 | site:gov.lr foreign affairs diplomatic protocol | – |
| Q0243 | LR | 12 | site:gov.lr infrastructure resilience | – |
| Q0244 | LR | 20 | site:gov.lr event permit public gatherings safety | – |
| Q0245 | LR | 21 | site:gov.lr disinformation false information | LA-430-9BD157ED2669 LA-430-D20E208A5348 |
| Q0246 | LR | 22 | site:gov.lr media literacy fact checking | LA-430-D20E208A5348 |
| Q0247 | LR | 26 | site:gov.lr disaster risk insurance | – |
| Q0248 | LR | 29 | site:gov.lr disaster evaluation lessons learned | – |
| Q0249 | NG | 8 | site:gov.ng foreign affairs diplomatic protocol | LA-566-CC815F3CA45D |
| Q0250 | NG | 10 | site:gov.ng maritime port authority | – |
| Q0251 | NG | 12 | site:gov.ng infrastructure resilience | – |
| Q0252 | NG | 21 | site:gov.ng disinformation false information | LA-566-B9AD6D5672E2 |
| Q0253 | NG | 23 | site:gov.ng laws legislation gazette | LA-566-C145463DAD01 LA-566-81DA881253A6 LA-566-64B6B5EB154E |
| Q0254 | NG | 25 | site:gov.ng meteorological climate | – |
| Q0255 | SH | 1 | site:sainthelena.gov.sh community violence prevention | LA-654-84D5D23F9B9C LA-654-DE06A47DE7F2 |
| Q0256 | SH | 2 | site:sainthelena.gov.sh election results commission | – |
| Q0257 | SH | 3 | site:sainthelena.gov.sh labour disputes strikes | – |
| Q0258 | SH | 5 | site:sainthelena.gov.sh company registry | LA-654-9E48B4B9F220 |
| Q0259 | SH | 8 | site:sainthelena.gov.sh foreign affairs diplomatic protocol | – |
| Q0260 | SH | 11 | site:sainthelena.gov.sh railway transport plan | – |
| Q0261 | SH | 13 | site:sainthelena.gov.sh environment monitoring pollution | – |
| Q0262 | SH | 16 | site:sainthelena.gov.sh telecommunications regulator | LA-654-C36B0B6BBA0B LA-654-A44356ABDDF1 |
| Q0263 | SH | 19 | site:sainthelena.gov.sh building code construction permits | LA-654-303ADE0DBE42 |
| Q0264 | SH | 20 | site:sainthelena.gov.sh event permit public gatherings safety | – |
| Q0265 | SH | 21 | site:sainthelena.gov.sh disinformation false information | – |
| Q0266 | SH | 22 | site:sainthelena.gov.sh media literacy fact checking | – |
| Q0267 | SH | 26 | site:sainthelena.gov.sh disaster risk insurance | – |
| Q0268 | SH | 27 | site:sainthelena.gov.sh occupational health safety | – |
| Q0269 | SH | 28 | site:sainthelena.gov.sh business continuity plan | – |
| Q0270 | SH | 29 | site:sainthelena.gov.sh disaster evaluation lessons learned | – |
| Q0271 | SH | 30 | site:sainthelena.gov.sh artificial intelligence strategy | – |
| Q0272 | SL | 1 | site:gov.sl community violence prevention | – |
| Q0273 | SL | 3 | site:gov.sl labour disputes strikes | – |
| Q0274 | SL | 10 | site:gov.sl maritime port authority | – |
| Q0275 | SL | 11 | site:gov.sl railway transport plan | LA-694-10CBF0980E97 |
| Q0276 | SL | 12 | site:gov.sl infrastructure resilience | – |
| Q0277 | SL | 13 | site:gov.sl environment monitoring pollution | – |
| Q0278 | SL | 16 | site:gov.sl telecommunications regulator | LA-694-FE6D3453ACF3 |
| Q0279 | SL | 20 | site:gov.sl event permit public gatherings safety | – |
| Q0280 | SL | 22 | site:gov.sl media literacy fact checking | LA-694-6BD745D9F882 |
| Q0281 | SL | 29 | site:gov.sl disaster evaluation lessons learned | – |
| Q0282 | AI | 1 | site:gov.ai community violence prevention | – |
| Q0283 | AI | 2 | site:gov.ai election results commission | – |
| Q0284 | AI | 3 | site:gov.ai labour disputes strikes | – |
| Q0285 | AI | 8 | site:gov.ai foreign affairs diplomatic protocol | – |
| Q0286 | AI | 11 | site:gov.ai railway transport plan | – |
| Q0287 | AI | 12 | site:gov.ai infrastructure resilience | – |
| Q0288 | AI | 13 | site:gov.ai environment monitoring pollution | – |
| Q0289 | AI | 16 | site:gov.ai telecommunications regulator | – |
| Q0290 | AI | 17 | site:gov.ai customs trade statistics | LA-660-BCA03452B753 |
| Q0291 | AI | 18 | site:gov.ai water quality drinking | – |
| Q0292 | AI | 20 | site:gov.ai event permit public gatherings safety | – |
| Q0293 | AI | 21 | site:gov.ai disinformation false information | – |
| Q0294 | AI | 22 | site:gov.ai media literacy fact checking | – |
| Q0295 | AI | 25 | site:gov.ai meteorological climate | – |
| Q0296 | AI | 26 | site:gov.ai disaster risk insurance | – |
| Q0297 | AI | 27 | site:gov.ai occupational health safety | – |
| Q0298 | AI | 28 | site:gov.ai business continuity plan | – |
| Q0299 | AI | 29 | site:gov.ai disaster evaluation lessons learned | – |
| Q0300 | AI | 30 | site:gov.ai artificial intelligence strategy | – |
| Q0301 | AG | 1 | site:gov.ag community violence prevention | – |
| Q0302 | AG | 4 | site:gov.ag crime statistics police | – |
| Q0303 | AG | 8 | site:gov.ag foreign affairs diplomatic protocol | – |
| Q0304 | AG | 11 | site:gov.ag railway transport plan | – |
| Q0305 | AG | 12 | site:gov.ag infrastructure resilience | – |
| Q0306 | AG | 13 | site:gov.ag environment monitoring pollution | – |
| Q0307 | AG | 19 | site:gov.ag building code construction permits | – |
| Q0308 | AG | 21 | site:gov.ag disinformation false information | – |
| Q0309 | AG | 22 | site:gov.ag media literacy fact checking | – |
| Q0310 | AG | 27 | site:gov.ag occupational health safety | – |
| Q0311 | AG | 28 | site:gov.ag business continuity plan | LA-028-F2B860EF734A |
| Q0312 | BS | 2 | site:bahamas.gov.bs election results commission | – |
| Q0313 | BS | 3 | site:bahamas.gov.bs labour disputes strikes | – |
| Q0314 | BS | 4 | site:bahamas.gov.bs crime statistics police | – |
| Q0315 | BS | 5 | site:bahamas.gov.bs company registry | – |
| Q0316 | BS | 10 | site:bahamas.gov.bs maritime port authority | – |
| Q0317 | BS | 11 | site:bahamas.gov.bs railway transport plan | – |
| Q0318 | BS | 12 | site:bahamas.gov.bs infrastructure resilience | – |
| Q0319 | BS | 13 | site:bahamas.gov.bs environment monitoring pollution | – |
| Q0320 | BS | 18 | site:bahamas.gov.bs water quality drinking | – |
| Q0321 | BS | 20 | site:bahamas.gov.bs event permit public gatherings safety | – |
| Q0322 | BS | 21 | site:bahamas.gov.bs disinformation false information | – |
| Q0323 | BS | 22 | site:bahamas.gov.bs media literacy fact checking | – |
| Q0324 | BS | 23 | site:bahamas.gov.bs laws legislation gazette | LA-044-5BC70762AF96 LA-044-369612262A77 |
| Q0325 | BS | 30 | site:bahamas.gov.bs artificial intelligence strategy | – |
| Q0326 | BB | 1 | site:gov.bb community violence prevention | – |
| Q0327 | BB | 5 | site:gov.bb company registry | – |
| Q0328 | BB | 11 | site:gov.bb railway transport plan | – |
| Q0329 | BB | 16 | site:gov.bb telecommunications regulator | LA-052-9F7F870BF3D5 LA-052-8742D4B7AB4D |
| Q0330 | BB | 20 | site:gov.bb event permit public gatherings safety | – |
| Q0331 | BB | 22 | site:gov.bb media literacy fact checking | – |
| Q0332 | BB | 26 | site:gov.bb disaster risk insurance | – |
| Q0333 | BB | 29 | site:gov.bb disaster evaluation lessons learned | – |
| Q0334 | BB | 30 | site:gov.bb artificial intelligence strategy | – |
| Q0335 | VG | 1 | site:bvi.gov.vg community violence prevention | LA-092-4968C73F2CF2 LA-092-4B4DAD229700 |
| Q0336 | VG | 2 | site:bvi.gov.vg election results commission | – |
| Q0337 | VG | 3 | site:bvi.gov.vg labour disputes strikes | – |
| Q0338 | VG | 4 | site:bvi.gov.vg crime statistics police | – |
| Q0339 | VG | 5 | site:bvi.gov.vg company registry | – |
| Q0340 | VG | 7 | site:bvi.gov.vg financial stability report | – |
| Q0341 | VG | 8 | site:bvi.gov.vg foreign affairs diplomatic protocol | – |
| Q0342 | VG | 10 | site:bvi.gov.vg maritime port authority | – |
| Q0343 | VG | 11 | site:bvi.gov.vg railway transport plan | – |
| Q0344 | VG | 12 | site:bvi.gov.vg infrastructure resilience | – |
| Q0345 | VG | 13 | site:bvi.gov.vg environment monitoring pollution | – |
| Q0346 | VG | 16 | site:bvi.gov.vg telecommunications regulator | – |
| Q0347 | VG | 19 | site:bvi.gov.vg building code construction permits | – |
| Q0348 | VG | 20 | site:bvi.gov.vg event permit public gatherings safety | – |
| Q0349 | VG | 21 | site:bvi.gov.vg disinformation false information | – |
| Q0350 | VG | 22 | site:bvi.gov.vg media literacy fact checking | – |
| Q0351 | VG | 26 | site:bvi.gov.vg disaster risk insurance | – |
| Q0352 | VG | 27 | site:bvi.gov.vg occupational health safety | – |
| Q0353 | VG | 28 | site:bvi.gov.vg business continuity plan | – |
| Q0354 | VG | 29 | site:bvi.gov.vg disaster evaluation lessons learned | – |
| Q0355 | VG | 30 | site:bvi.gov.vg artificial intelligence strategy | – |
| Q0356 | KY | 1 | site:gov.ky community violence prevention | LA-136-59A4865D2CB9 |
| Q0357 | KY | 3 | site:gov.ky labour disputes strikes | – |
| Q0358 | KY | 5 | site:gov.ky company registry | – |
| Q0359 | KY | 7 | site:gov.ky financial stability report | – |
| Q0360 | KY | 8 | site:gov.ky foreign affairs diplomatic protocol | – |
| Q0361 | KY | 10 | site:gov.ky maritime port authority | – |
| Q0362 | KY | 11 | site:gov.ky railway transport plan | – |
| Q0363 | KY | 12 | site:gov.ky infrastructure resilience | – |
| Q0364 | KY | 13 | site:gov.ky environment monitoring pollution | LA-136-E4FCCEBAAC30 |
| Q0365 | KY | 14 | site:gov.ky public health surveillance | – |
| Q0366 | KY | 16 | site:gov.ky telecommunications regulator | – |
| Q0367 | KY | 17 | site:gov.ky customs trade statistics | LA-136-DB6B6FF3DC48 |
| Q0368 | KY | 18 | site:gov.ky water quality drinking | LA-136-3829009F6B18 LA-136-A02F6C76D76E |
| Q0369 | KY | 20 | site:gov.ky event permit public gatherings safety | – |
| Q0370 | KY | 22 | site:gov.ky media literacy fact checking | – |
| Q0371 | KY | 26 | site:gov.ky disaster risk insurance | – |
| Q0372 | KY | 27 | site:gov.ky occupational health safety | – |
| Q0373 | KY | 28 | site:gov.ky business continuity plan | – |
| Q0374 | KY | 29 | site:gov.ky disaster evaluation lessons learned | LA-136-34A027F28CFF |
| Q0375 | DM | 1 | site:gov.dm community violence prevention | LA-212-C5F848D08443 |
| Q0376 | DM | 3 | site:gov.dm labour disputes strikes | – |
| Q0377 | DM | 4 | site:gov.dm crime statistics police | – |
| Q0378 | DM | 11 | site:gov.dm railway transport plan | – |
| Q0379 | DM | 13 | site:gov.dm environment monitoring pollution | – |
| Q0380 | DM | 16 | site:gov.dm telecommunications regulator | LA-212-79527AE70293 |
| Q0381 | DM | 20 | site:gov.dm event permit public gatherings safety | – |
| Q0382 | DM | 21 | site:gov.dm disinformation false information | – |
| Q0383 | DM | 22 | site:gov.dm media literacy fact checking | – |
| Q0384 | DM | 27 | site:gov.dm occupational health safety | – |
| Q0385 | DM | 28 | site:gov.dm business continuity plan | – |
| Q0386 | DM | 29 | site:gov.dm disaster evaluation lessons learned | – |
| Q0387 | GD | 1 | site:gov.gd community violence prevention | LA-308-9882CF916441 |
| Q0388 | GD | 3 | site:gov.gd labour disputes strikes | LA-308-36593384CD05 |
| Q0389 | GD | 4 | site:gov.gd crime statistics police | – |
| Q0390 | GD | 5 | site:gov.gd company registry | – |
| Q0391 | GD | 8 | site:gov.gd foreign affairs diplomatic protocol | – |
| Q0392 | GD | 10 | site:gov.gd maritime port authority | – |
| Q0393 | GD | 11 | site:gov.gd railway transport plan | – |
| Q0394 | GD | 13 | site:gov.gd environment monitoring pollution | – |
| Q0395 | GD | 20 | site:gov.gd event permit public gatherings safety | – |
| Q0396 | GD | 21 | site:gov.gd disinformation false information | – |
| Q0397 | GD | 22 | site:gov.gd media literacy fact checking | – |
| Q0398 | GD | 28 | site:gov.gd business continuity plan | – |
| Q0399 | JM | 1 | site:gov.jm community violence prevention | LA-388-7A9E14483171 LA-388-9F3FFE9139E1 LA-388-3D10CCE8AE48 LA-388-419B4699C91E LA-388-6E3E5F406073 |
| Q0400 | JM | 3 | site:gov.jm labour disputes strikes | – |
| Q0401 | JM | 5 | site:gov.jm company registry | – |
| Q0402 | JM | 7 | site:gov.jm financial stability report | – |
| Q0403 | JM | 8 | site:gov.jm foreign affairs diplomatic protocol | LA-388-2003F324B019 |
| Q0404 | JM | 12 | site:gov.jm infrastructure resilience | – |
| Q0405 | JM | 13 | site:gov.jm environment monitoring pollution | – |
| Q0406 | JM | 19 | site:gov.jm building code construction permits | – |
| Q0407 | MS | 1 | site:gov.ms community violence prevention | LA-500-B88480B94B2A |
| Q0408 | MS | 5 | site:gov.ms company registry | – |
| Q0409 | MS | 6 | site:gov.ms court judgments database | LA-500-928A3C35DB14 LA-500-898BF484F012 LA-500-918BC528B9FA |
| Q0410 | MS | 8 | site:gov.ms foreign affairs diplomatic protocol | LA-500-BFA071D252C2 |
| Q0411 | MS | 11 | site:gov.ms railway transport plan | – |
| Q0412 | MS | 12 | site:gov.ms infrastructure resilience | – |
| Q0413 | MS | 13 | site:gov.ms environment monitoring pollution | – |
| Q0414 | MS | 16 | site:gov.ms telecommunications regulator | – |
| Q0415 | MS | 19 | site:gov.ms building code construction permits | – |
| Q0416 | MS | 20 | site:gov.ms event permit public gatherings safety | – |
| Q0417 | MS | 21 | site:gov.ms disinformation false information | – |
| Q0418 | MS | 22 | site:gov.ms media literacy fact checking | – |
| Q0419 | MS | 23 | site:gov.ms laws legislation gazette | LA-500-1D7B446AE423 |
| Q0420 | MS | 26 | site:gov.ms disaster risk insurance | LA-500-9ADBF0445E91 |
| Q0421 | MS | 27 | site:gov.ms occupational health safety | LA-500-4B94457061F1 |
| Q0422 | MS | 29 | site:gov.ms disaster evaluation lessons learned | – |
| Q0423 | MS | 30 | site:gov.ms artificial intelligence strategy | – |
| Q0424 | KN | 1 | site:gov.kn community violence prevention | – |
| Q0425 | KN | 3 | site:gov.kn labour disputes strikes | – |
| Q0426 | KN | 11 | site:gov.kn railway transport plan | – |
| Q0427 | KN | 12 | site:gov.kn infrastructure resilience | – |
| Q0428 | KN | 13 | site:gov.kn environment monitoring pollution | – |
| Q0429 | KN | 19 | site:gov.kn building code construction permits | – |
| Q0430 | KN | 21 | site:gov.kn disinformation false information | LA-659-02570A59391D |
| Q0431 | KN | 24 | site:gov.kn population census | LA-659-574AC3C413C0 LA-659-32B85E7DCF8F |
| Q0432 | KN | 25 | site:gov.kn meteorological climate | LA-659-265785C539F9 |
| Q0433 | KN | 26 | site:gov.kn disaster risk insurance | – |
| Q0434 | KN | 27 | site:gov.kn occupational health safety | – |
| Q0435 | KN | 28 | site:gov.kn business continuity plan | LA-659-209EE94B3B8A |
| Q0436 | KN | 29 | site:gov.kn disaster evaluation lessons learned | LA-659-022F73D20705 |
| Q0437 | KN | 30 | site:gov.kn artificial intelligence strategy | – |
| Q0438 | LC | 3 | site:govt.lc labour disputes strikes | – |
| Q0439 | LC | 6 | site:govt.lc court judgments database | – |
| Q0440 | LC | 11 | site:govt.lc railway transport plan | – |
| Q0441 | LC | 12 | site:govt.lc infrastructure resilience | – |
| Q0442 | LC | 13 | site:govt.lc environment monitoring pollution | – |
| Q0443 | LC | 18 | site:govt.lc water quality drinking | – |
| Q0444 | LC | 19 | site:govt.lc building code construction permits | LA-662-A755EC13BFEB LA-662-A228325F5B9D |
| Q0445 | LC | 20 | site:govt.lc event permit public gatherings safety | – |
| Q0446 | LC | 21 | site:govt.lc disinformation false information | – |
| Q0447 | LC | 22 | site:govt.lc media literacy fact checking | – |
| Q0448 | VC | 1 | site:gov.vc community violence prevention | – |
| Q0449 | VC | 3 | site:gov.vc labour disputes strikes | – |
| Q0450 | VC | 5 | site:gov.vc company registry | – |
| Q0451 | VC | 6 | site:gov.vc court judgments database | – |
| Q0452 | VC | 8 | site:gov.vc foreign affairs diplomatic protocol | – |
| Q0453 | VC | 11 | site:gov.vc railway transport plan | – |
| Q0454 | VC | 12 | site:gov.vc infrastructure resilience | – |
| Q0455 | VC | 13 | site:gov.vc environment monitoring pollution | – |
| Q0456 | VC | 16 | site:gov.vc telecommunications regulator | LA-670-8763F4845E6B |
| Q0457 | VC | 21 | site:gov.vc disinformation false information | – |
| Q0458 | VC | 22 | site:gov.vc media literacy fact checking | – |
| Q0459 | VC | 28 | site:gov.vc business continuity plan | LA-670-0F69D0D0F6F1 LA-670-0999046DDD3F |
| Q0460 | VC | 30 | site:gov.vc artificial intelligence strategy | – |
| Q0461 | SX | 1 | site:sintmaartengov.org community violence prevention | – |
| Q0462 | SX | 2 | site:sintmaartengov.org election results commission | – |
| Q0463 | SX | 3 | site:sintmaartengov.org labour disputes strikes | – |
| Q0464 | SX | 4 | site:sintmaartengov.org crime statistics police | – |
| Q0465 | SX | 5 | site:sintmaartengov.org company registry | – |
| Q0466 | SX | 6 | site:sintmaartengov.org court judgments database | – |
| Q0467 | SX | 8 | site:sintmaartengov.org foreign affairs diplomatic protocol | – |
| Q0468 | SX | 11 | site:sintmaartengov.org railway transport plan | – |
| Q0469 | SX | 12 | site:sintmaartengov.org infrastructure resilience | – |
| Q0470 | SX | 13 | site:sintmaartengov.org environment monitoring pollution | – |
| Q0471 | SX | 14 | site:sintmaartengov.org public health surveillance | LA-534-52E02F1E2BA1 |
| Q0472 | SX | 15 | site:sintmaartengov.org disaster emergency management | LA-534-1A192DF97163 |
| Q0473 | SX | 16 | site:sintmaartengov.org telecommunications regulator | – |
| Q0474 | SX | 19 | site:sintmaartengov.org building code construction permits | LA-534-01EBA1DC8F03 |
| Q0475 | SX | 20 | site:sintmaartengov.org event permit public gatherings safety | – |
| Q0476 | SX | 21 | site:sintmaartengov.org disinformation false information | – |
| Q0477 | SX | 22 | site:sintmaartengov.org media literacy fact checking | – |
| Q0478 | SX | 23 | site:sintmaartengov.org laws legislation gazette | LA-534-3B8FED873A1E LA-534-97F29AA36669 LA-534-94EAF841DFF9 |
| Q0479 | SX | 25 | site:sintmaartengov.org meteorological climate | – |
| Q0480 | SX | 27 | site:sintmaartengov.org occupational health safety | – |
| Q0481 | SX | 28 | site:sintmaartengov.org business continuity plan | – |
| Q0482 | SX | 29 | site:sintmaartengov.org disaster evaluation lessons learned | – |
| Q0483 | SX | 30 | site:sintmaartengov.org artificial intelligence strategy | – |
| Q0484 | TT | 8 | site:gov.tt foreign affairs diplomatic protocol | – |
| Q0485 | TT | 11 | site:gov.tt railway transport plan | – |
| Q0486 | TT | 12 | site:gov.tt infrastructure resilience | – |
| Q0487 | TT | 13 | site:gov.tt environment monitoring pollution | – |
| Q0488 | TT | 16 | site:gov.tt telecommunications regulator | LA-780-F6F6E7C15D2A |
| Q0489 | TT | 18 | site:gov.tt water quality drinking | – |
| Q0490 | TT | 20 | site:gov.tt event permit public gatherings safety | – |
| Q0491 | TT | 21 | site:gov.tt disinformation false information | – |
| Q0492 | TT | 22 | site:gov.tt media literacy fact checking | – |
| Q0493 | TT | 26 | site:gov.tt disaster risk insurance | – |
| Q0494 | TC | 1 | site:gov.tc community violence prevention | – |
| Q0495 | TC | 3 | site:gov.tc labour disputes strikes | – |
| Q0496 | TC | 5 | site:gov.tc company registry | – |
| Q0497 | TC | 6 | site:gov.tc court judgments database | – |
| Q0498 | TC | 8 | site:gov.tc foreign affairs diplomatic protocol | – |
| Q0499 | TC | 11 | site:gov.tc railway transport plan | – |
| Q0500 | TC | 12 | site:gov.tc infrastructure resilience | – |
| Q0501 | TC | 15 | site:gov.tc disaster emergency management | LA-796-31E6A2F4A1B7 LA-796-5774ABB76CEA LA-796-D8C674B5E73D LA-796-9EDC7B5C0E60 |
| Q0502 | TC | 17 | site:gov.tc customs trade statistics | – |
| Q0503 | TC | 18 | site:gov.tc water quality drinking | LA-796-9048C9C2C7AA LA-796-C41FED406A97 |
| Q0504 | TC | 19 | site:gov.tc building code construction permits | – |
| Q0505 | TC | 20 | site:gov.tc event permit public gatherings safety | – |
| Q0506 | TC | 21 | site:gov.tc disinformation false information | LA-796-B4B23C55E67A |
| Q0507 | TC | 22 | site:gov.tc media literacy fact checking | – |
| Q0508 | TC | 23 | site:gov.tc laws legislation gazette | LA-796-5DDD18C41D92 LA-796-BA5D26D7ECF0 LA-796-2FD5CB6E073C |
| Q0509 | TC | 26 | site:gov.tc disaster risk insurance | – |
| Q0510 | TC | 28 | site:gov.tc business continuity plan | LA-796-9B9633DE9501 |
| Q0511 | TC | 29 | site:gov.tc disaster evaluation lessons learned | – |
| Q0512 | TC | 30 | site:gov.tc artificial intelligence strategy | – |
| Q0513 | VI | 1 | site:vi.gov community violence prevention | LA-850-6A911D0015DA |
| Q0514 | VI | 2 | site:vi.gov election results commission | – |
| Q0515 | VI | 3 | site:vi.gov labour disputes strikes | – |
| Q0516 | VI | 6 | site:vi.gov court judgments database | – |
| Q0517 | VI | 7 | site:vi.gov financial stability report | – |
| Q0518 | VI | 8 | site:vi.gov foreign affairs diplomatic protocol | – |
| Q0519 | VI | 11 | site:vi.gov railway transport plan | – |
| Q0520 | VI | 12 | site:vi.gov infrastructure resilience | – |
| Q0521 | VI | 15 | site:vi.gov disaster emergency management | LA-850-9B3CFFD37CD9 LA-850-2FB027687DA5 LA-850-09233E3FF1C6 |
| Q0522 | VI | 16 | site:vi.gov telecommunications regulator | LA-850-6098622B9A50 |
| Q0523 | VI | 17 | site:vi.gov customs trade statistics | – |
| Q0524 | VI | 20 | site:vi.gov event permit public gatherings safety | LA-850-EFFE602539C7 LA-850-AF1E180602DF |
| Q0525 | VI | 21 | site:vi.gov disinformation false information | – |
| Q0526 | VI | 22 | site:vi.gov media literacy fact checking | – |
| Q0527 | VI | 23 | site:vi.gov laws legislation gazette | – |
| Q0528 | VI | 25 | site:vi.gov meteorological climate | LA-850-FB1ABEC4023A |
| Q0529 | VI | 26 | site:vi.gov disaster risk insurance | – |
| Q0530 | VI | 27 | site:vi.gov occupational health safety | – |
| Q0531 | VI | 28 | site:vi.gov business continuity plan | – |
| Q0532 | VI | 29 | site:vi.gov disaster evaluation lessons learned | – |
| Q0533 | VI | 30 | site:vi.gov artificial intelligence strategy | LA-850-A4BD12848F54 |
| Q0534 | BZ | 1 | site:gov.bz community violence prevention | – |
| Q0535 | BZ | 3 | site:gov.bz labour disputes strikes | – |
| Q0536 | BZ | 5 | site:gov.bz company registry | – |
| Q0537 | BZ | 8 | site:gov.bz foreign affairs diplomatic protocol | LA-084-41CBD55D5BBF |
| Q0538 | BZ | 11 | site:gov.bz railway transport plan | – |
| Q0539 | BZ | 13 | site:gov.bz environment monitoring pollution | – |
| Q0540 | BZ | 16 | site:gov.bz telecommunications regulator | LA-084-8A6DF72C9617 |
| Q0541 | BZ | 20 | site:gov.bz event permit public gatherings safety | – |
| Q0542 | BZ | 21 | site:gov.bz disinformation false information | – |
| Q0543 | BZ | 22 | site:gov.bz media literacy fact checking | – |
| Q0544 | BZ | 28 | site:gov.bz business continuity plan | – |
| Q0545 | FK | 1 | site:falklands.gov.fk community violence prevention | – |
| Q0546 | FK | 3 | site:falklands.gov.fk labour disputes strikes | – |
| Q0547 | FK | 4 | site:falklands.gov.fk crime statistics police | – |
| Q0548 | FK | 7 | site:falklands.gov.fk financial stability report | – |
| Q0549 | FK | 8 | site:falklands.gov.fk foreign affairs diplomatic protocol | – |
| Q0550 | FK | 11 | site:falklands.gov.fk railway transport plan | – |
| Q0551 | FK | 12 | site:falklands.gov.fk infrastructure resilience | – |
| Q0552 | FK | 14 | site:falklands.gov.fk public health surveillance | LA-238-62F57581042B |
| Q0553 | FK | 15 | site:falklands.gov.fk disaster emergency management | – |
| Q0554 | FK | 17 | site:falklands.gov.fk customs trade statistics | – |
| Q0555 | FK | 20 | site:falklands.gov.fk event permit public gatherings safety | – |
| Q0556 | FK | 21 | site:falklands.gov.fk disinformation false information | – |
| Q0557 | FK | 22 | site:falklands.gov.fk media literacy fact checking | – |
| Q0558 | FK | 25 | site:falklands.gov.fk meteorological climate | – |
| Q0559 | FK | 26 | site:falklands.gov.fk disaster risk insurance | – |
| Q0560 | FK | 28 | site:falklands.gov.fk business continuity plan | – |
| Q0561 | FK | 29 | site:falklands.gov.fk disaster evaluation lessons learned | – |
| Q0562 | FK | 30 | site:falklands.gov.fk artificial intelligence strategy | – |
| Q0563 | GY | 1 | site:gov.gy community violence prevention | LA-328-8D94B85F0332 |
| Q0564 | GY | 3 | site:gov.gy labour disputes strikes | – |
| Q0565 | GY | 5 | site:gov.gy company registry | – |
| Q0566 | GY | 8 | site:gov.gy foreign affairs diplomatic protocol | – |
| Q0567 | GY | 11 | site:gov.gy railway transport plan | – |
| Q0568 | GY | 12 | site:gov.gy infrastructure resilience | – |
| Q0569 | GY | 13 | site:gov.gy environment monitoring pollution | – |
| Q0570 | GY | 16 | site:gov.gy telecommunications regulator | LA-328-884DFA462A88 |
| Q0571 | GY | 19 | site:gov.gy building code construction permits | – |
| Q0572 | GY | 20 | site:gov.gy event permit public gatherings safety | – |
| Q0573 | GY | 21 | site:gov.gy disinformation false information | LA-328-35A509CC0CA1 |
| Q0574 | GY | 22 | site:gov.gy media literacy fact checking | – |
| Q0575 | GY | 26 | site:gov.gy disaster risk insurance | – |
| Q0576 | GY | 28 | site:gov.gy business continuity plan | – |
| Q0577 | GY | 29 | site:gov.gy disaster evaluation lessons learned | – |
| Q0578 | GS | 1 | site:gov.gs community violence prevention | – |
| Q0579 | GS | 2 | site:gov.gs election results commission | – |
| Q0580 | GS | 3 | site:gov.gs labour disputes strikes | – |
| Q0581 | GS | 5 | site:gov.gs company registry | – |
| Q0582 | GS | 6 | site:gov.gs court judgments database | – |
| Q0583 | GS | 7 | site:gov.gs financial stability report | – |
| Q0584 | GS | 8 | site:gov.gs foreign affairs diplomatic protocol | – |
| Q0585 | GS | 11 | site:gov.gs railway transport plan | – |
| Q0586 | GS | 12 | site:gov.gs infrastructure resilience | – |
| Q0587 | GS | 13 | site:gov.gs environment monitoring pollution | – |
| Q0588 | GS | 14 | site:gov.gs public health surveillance | LA-239-8536A0544B66 |
| Q0589 | GS | 15 | site:gov.gs disaster emergency management | – |
| Q0590 | GS | 16 | site:gov.gs telecommunications regulator | LA-239-5B2D84277313 |
| Q0591 | GS | 19 | site:gov.gs building code construction permits | – |
| Q0592 | GS | 20 | site:gov.gs event permit public gatherings safety | – |
| Q0593 | GS | 21 | site:gov.gs disinformation false information | – |
| Q0594 | GS | 22 | site:gov.gs media literacy fact checking | – |
| Q0595 | GS | 24 | site:gov.gs population census | LA-239-697429C95A2B |
| Q0596 | GS | 25 | site:gov.gs meteorological climate | LA-239-A4FBC275C34D |
| Q0597 | GS | 26 | site:gov.gs disaster risk insurance | – |
| Q0598 | GS | 27 | site:gov.gs occupational health safety | – |
| Q0599 | GS | 28 | site:gov.gs business continuity plan | – |
| Q0600 | GS | 29 | site:gov.gs disaster evaluation lessons learned | – |
| Q0601 | GS | 30 | site:gov.gs artificial intelligence strategy | – |
| Q0602 | BM | 2 | site:gov.bm election results commission | LA-060-07DAF838E9AE |
| Q0603 | BM | 8 | site:gov.bm foreign affairs diplomatic protocol | – |
| Q0604 | BM | 11 | site:gov.bm railway transport plan | – |
| Q0605 | BM | 12 | site:gov.bm infrastructure resilience | – |
| Q0606 | BM | 16 | site:gov.bm telecommunications regulator | – |
| Q0607 | BM | 18 | site:gov.bm water quality drinking | LA-060-756F65CB0365 LA-060-82621FCC0771 |
| Q0608 | BM | 20 | site:gov.bm event permit public gatherings safety | – |
| Q0609 | BM | 22 | site:gov.bm media literacy fact checking | – |
| Q0610 | BM | 26 | site:gov.bm disaster risk insurance | – |
| Q0611 | BM | 28 | site:gov.bm business continuity plan | – |
| Q0612 | BM | 29 | site:gov.bm disaster evaluation lessons learned | – |
| Q0613 | CA | 1 | site:canada.ca community violence prevention | LA-124-63E3A76C04BA LA-124-68812A9B5873 LA-124-6D8EBA42A9F6 LA-124-F3C37AE8E1A2 LA-124-D6D6006790A1 LA-124-59376A625EA4 LA-124-8022D04F5E61 LA-124-72C067A5C43F LA-124-3018AD6041F4 LA-124-B325844728D0 LA-124-956F5268A9EA LA-124-F6B95526BD6E LA-124-F7D50B7B9E52 LA-124-692F89C2A22C LA-124-E0EC84AB344F LA-124-ED2B041A25AC LA-124-A37BA01BD70A LA-124-2EE3E8C3A7A6 |
| Q0614 | CA | 6 | site:canada.ca court judgments database | – |
| Q0615 | CA | 7 | site:canada.ca financial stability report | LA-124-3B3AAEC44435 |
| Q0616 | CA | 10 | site:canada.ca maritime port authority | – |
| Q0617 | CA | 11 | site:canada.ca railway transport plan | – |
| Q0618 | CA | 12 | site:canada.ca infrastructure resilience | – |
| Q0619 | CA | 15 | site:canada.ca disaster emergency management | LA-124-D75F0952A505 LA-124-FB662F8C85EE LA-124-F3B36ECF56D3 |
| Q0620 | CA | 22 | site:canada.ca media literacy fact checking | LA-124-504A9122F8AF |
| Q0621 | CA | 23 | site:canada.ca laws legislation gazette | LA-124-BF9CBC7E63FB |
| Q0622 | CA | 24 | site:canada.ca population census | LA-124-72A87692C729 |
| Q0623 | CA | 29 | site:canada.ca disaster evaluation lessons learned | – |
| Q0624 | US | 5 | site:gov company registry | LA-840-54CB46D2BFCB LA-840-F5C4ABE30156 LA-840-73CE1C33F373 LA-840-0169480E662A LA-840-C019DB115A99 |
| Q0625 | US | 8 | site:gov foreign affairs diplomatic protocol | LA-840-AB1B38D8698E |
| Q0626 | US | 11 | site:gov railway transport plan | – |
| Q0627 | US | 12 | site:gov infrastructure resilience | LA-840-9A241E8FB490 LA-840-0D112544B6EB |
| Q0628 | US | 13 | site:gov environment monitoring pollution | – |
| Q0629 | US | 16 | site:gov telecommunications regulator | LA-840-726DBAF319F9 LA-840-706DBC61A498 |
| Q0630 | US | 22 | site:gov media literacy fact checking | LA-840-438E81B53262 LA-840-4D3D23D241AB LA-840-3AA78D43AA43 LA-840-1D3EF7C4BB9B LA-840-B97E52DFDF86 LA-840-E29E4D87E870 LA-840-9070D7D2E458 |
| Q0631 | US | 23 | site:gov laws legislation gazette | – |
| Q0632 | AQ | 1 | site:ats.aq community violence prevention | – |
| Q0633 | AQ | 2 | site:ats.aq election results commission | – |
| Q0634 | AQ | 3 | site:ats.aq labour disputes strikes | – |
| Q0635 | AQ | 4 | site:ats.aq crime statistics police | – |
| Q0636 | AQ | 5 | site:ats.aq company registry | – |
| Q0637 | AQ | 6 | site:ats.aq court judgments database | – |
| Q0638 | AQ | 7 | site:ats.aq financial stability report | – |
| Q0639 | AQ | 8 | site:ats.aq foreign affairs diplomatic protocol | – |
| Q0640 | AQ | 10 | site:ats.aq maritime port authority | – |
| Q0641 | AQ | 11 | site:ats.aq railway transport plan | – |
| Q0642 | AQ | 12 | site:ats.aq infrastructure resilience | – |
| Q0643 | AQ | 14 | site:ats.aq public health surveillance | – |
| Q0644 | AQ | 15 | site:ats.aq disaster emergency management | – |
| Q0645 | AQ | 16 | site:ats.aq telecommunications regulator | – |
| Q0646 | AQ | 18 | site:ats.aq water quality drinking | LA-010-30CC1C70F14A |
| Q0647 | AQ | 19 | site:ats.aq building code construction permits | – |
| Q0648 | AQ | 20 | site:ats.aq event permit public gatherings safety | – |
| Q0649 | AQ | 21 | site:ats.aq disinformation false information | – |
| Q0650 | AQ | 22 | site:ats.aq media literacy fact checking | – |
| Q0651 | AQ | 24 | site:ats.aq population census | – |
| Q0652 | AQ | 26 | site:ats.aq disaster risk insurance | – |
| Q0653 | AQ | 27 | site:ats.aq occupational health safety | – |
| Q0654 | AQ | 28 | site:ats.aq business continuity plan | – |
| Q0655 | AQ | 29 | site:ats.aq disaster evaluation lessons learned | – |
| Q0656 | AQ | 30 | site:ats.aq artificial intelligence strategy | – |
| Q0657 | HK | 1 | site:gov.hk community violence prevention | LA-344-63A40DE4C03C |
| Q0658 | HK | 8 | site:gov.hk foreign affairs diplomatic protocol | LA-344-48855E60EFCD LA-344-72A081E49A27 |
| Q0659 | HK | 10 | site:gov.hk maritime port authority | – |
| Q0660 | HK | 14 | site:gov.hk public health surveillance | LA-344-0865CB0502E0 |
| Q0661 | HK | 21 | site:gov.hk disinformation false information | LA-344-BF3B3642E55E LA-344-8A6BEF201B6C |
| Q0662 | HK | 22 | site:gov.hk media literacy fact checking | LA-344-4A484FE7944B LA-344-C1E012D7D15A |
| Q0663 | HK | 25 | site:gov.hk meteorological climate | LA-344-601E6F9BF5CA |
| Q0664 | HK | 26 | site:gov.hk disaster risk insurance | – |
| Q0665 | HK | 29 | site:gov.hk disaster evaluation lessons learned | – |
| Q0666 | PH | 1 | site:gov.ph community violence prevention | – |
| Q0667 | PH | 8 | site:gov.ph foreign affairs diplomatic protocol | LA-608-05B49264F4B7 LA-608-5144C7F2FF11 LA-608-D34982F99225 |
| Q0668 | PH | 10 | site:gov.ph maritime port authority | – |
| Q0669 | PH | 11 | site:gov.ph railway transport plan | – |
| Q0670 | PH | 13 | site:gov.ph environment monitoring pollution | – |
| Q0671 | PH | 19 | site:gov.ph building code construction permits | LA-608-FC639700AE96 LA-608-CD92BD8A624A LA-608-8EA3FF3B6D2B |
| Q0672 | PH | 20 | site:gov.ph event permit public gatherings safety | – |
| Q0673 | SG | 1 | site:gov.sg community violence prevention | – |
| Q0674 | SG | 2 | site:gov.sg election results commission | – |
| Q0675 | SG | 8 | site:gov.sg foreign affairs diplomatic protocol | – |
| Q0676 | SG | 12 | site:gov.sg infrastructure resilience | LA-702-81558DDE3200 |
| Q0677 | SG | 19 | site:gov.sg building code construction permits | – |
| Q0678 | SG | 22 | site:gov.sg media literacy fact checking | LA-702-684DDB3323B9 LA-702-C302576878FB |
| Q0679 | SG | 25 | site:gov.sg meteorological climate | – |
| Q0680 | SG | 26 | site:gov.sg disaster risk insurance | – |
| Q0681 | BT | 1 | site:gov.bt community violence prevention | – |
| Q0682 | BT | 3 | site:gov.bt labour disputes strikes | – |
| Q0683 | BT | 7 | site:gov.bt financial stability report | – |
| Q0684 | BT | 11 | site:gov.bt railway transport plan | LA-064-32C9073871BB |
| Q0685 | BT | 20 | site:gov.bt event permit public gatherings safety | – |
| Q0686 | BT | 21 | site:gov.bt disinformation false information | – |
| Q0687 | BT | 26 | site:gov.bt disaster risk insurance | – |
| Q0688 | BT | 27 | site:gov.bt occupational health safety | LA-064-6D9E8570B165 |
| Q0689 | BT | 28 | site:gov.bt business continuity plan | LA-064-1B6DCF3F282F |
| Q0690 | IN | 1 | site:gov.in community violence prevention | LA-356-4EDE47B908CF |
| Q0691 | IN | 5 | site:gov.in company registry | – |
| Q0692 | IN | 6 | site:gov.in court judgments database | – |
| Q0693 | IN | 7 | site:gov.in financial stability report | – |
| Q0694 | IN | 12 | site:gov.in infrastructure resilience | – |
| Q0695 | IN | 13 | site:gov.in environment monitoring pollution | LA-356-37C3F4357929 LA-356-EF06683DB6EA |
| Q0696 | IN | 21 | site:gov.in disinformation false information | LA-356-694031E2F016 |
| Q0697 | IN | 22 | site:gov.in media literacy fact checking | LA-356-29478B5D105C LA-356-0DFF18F91F2B LA-356-FFC93A495188 |
| Q0698 | IN | 23 | site:gov.in laws legislation gazette | LA-356-842178CC9CA8 LA-356-749C46774CCD LA-356-CC952AE4BE87 LA-356-380883271876 LA-356-43D381F8CCBD LA-356-FF1E601684E0 |
| Q0699 | MV | 3 | site:gov.mv labour disputes strikes | – |
| Q0700 | MV | 6 | site:gov.mv court judgments database | – |
| Q0701 | MV | 8 | site:gov.mv foreign affairs diplomatic protocol | – |
| Q0702 | MV | 11 | site:gov.mv railway transport plan | – |
| Q0703 | MV | 13 | site:gov.mv environment monitoring pollution | – |
| Q0704 | MV | 19 | site:gov.mv building code construction permits | LA-462-81F74B199A7A |
| Q0705 | MV | 20 | site:gov.mv event permit public gatherings safety | LA-462-545D7C735739 |
| Q0706 | MV | 21 | site:gov.mv disinformation false information | – |
| Q0707 | MV | 22 | site:gov.mv media literacy fact checking | – |
| Q0708 | MV | 23 | site:gov.mv laws legislation gazette | LA-462-BD921DB00145 LA-462-697F04152499 |
| Q0709 | MV | 27 | site:gov.mv occupational health safety | LA-462-D242B3A66412 |
| Q0710 | MV | 29 | site:gov.mv disaster evaluation lessons learned | – |
| Q0711 | PK | 1 | site:gov.pk community violence prevention | LA-586-285CA51DFD98 LA-586-E01FA435D667 |
| Q0712 | PK | 2 | site:gov.pk election results commission | LA-586-A6DC7C9F4512 |
| Q0713 | PK | 7 | site:gov.pk financial stability report | – |
| Q0714 | PK | 8 | site:gov.pk foreign affairs diplomatic protocol | – |
| Q0715 | PK | 12 | site:gov.pk infrastructure resilience | LA-586-70EF718A9587 |
| Q0716 | PK | 19 | site:gov.pk building code construction permits | LA-586-6B1737E61CEA |
| Q0717 | PK | 20 | site:gov.pk event permit public gatherings safety | LA-586-52DC0660FE6A LA-586-3E62FE8AAABE LA-586-196C67AD702E LA-586-FF8D443FE2EF |
| Q0718 | PK | 23 | site:gov.pk laws legislation gazette | – |
| Q0719 | PK | 25 | site:gov.pk meteorological climate | LA-586-90D2606875FE LA-586-8AD598B58376 |
| Q0720 | PK | 28 | site:gov.pk business continuity plan | – |
| Q0721 | LK | 1 | site:gov.lk community violence prevention | – |
| Q0722 | LK | 4 | site:gov.lk crime statistics police | – |
| Q0723 | LK | 5 | site:gov.lk company registry | – |
| Q0724 | LK | 11 | site:gov.lk railway transport plan | – |
| Q0725 | LK | 12 | site:gov.lk infrastructure resilience | – |
| Q0726 | LK | 13 | site:gov.lk environment monitoring pollution | – |
| Q0727 | LK | 19 | site:gov.lk building code construction permits | LA-144-8621F86E3BEA |
| Q0728 | LK | 20 | site:gov.lk event permit public gatherings safety | – |
| Q0729 | LK | 22 | site:gov.lk media literacy fact checking | LA-144-EF218F9643FA |
| Q0730 | GG | 1 | site:gov.gg community violence prevention | – |
| Q0731 | GG | 2 | site:gov.gg election results commission | LA-831-F8D4040D7BD0 |
| Q0732 | GG | 3 | site:gov.gg labour disputes strikes | – |
| Q0733 | GG | 4 | site:gov.gg crime statistics police | – |
| Q0734 | GG | 5 | site:gov.gg company registry | – |
| Q0735 | GG | 7 | site:gov.gg financial stability report | – |
| Q0736 | GG | 8 | site:gov.gg foreign affairs diplomatic protocol | – |
| Q0737 | GG | 11 | site:gov.gg railway transport plan | – |
| Q0738 | GG | 12 | site:gov.gg infrastructure resilience | – |
| Q0739 | GG | 13 | site:gov.gg environment monitoring pollution | LA-831-0A133B830D72 |
| Q0740 | GG | 14 | site:gov.gg public health surveillance | – |
| Q0741 | GG | 15 | site:gov.gg disaster emergency management | – |
| Q0742 | GG | 16 | site:gov.gg telecommunications regulator | – |
| Q0743 | GG | 17 | site:gov.gg customs trade statistics | – |
| Q0744 | GG | 18 | site:gov.gg water quality drinking | – |
| Q0745 | GG | 19 | site:gov.gg building code construction permits | – |
| Q0746 | GG | 20 | site:gov.gg event permit public gatherings safety | – |
| Q0747 | GG | 21 | site:gov.gg disinformation false information | – |
| Q0748 | GG | 22 | site:gov.gg media literacy fact checking | – |
| Q0749 | GG | 23 | site:gov.gg laws legislation gazette | LA-831-808555BEF1E2 LA-831-9FCEF0400652 LA-831-A69CB3770DBB |
| Q0750 | GG | 24 | site:gov.gg population census | – |
| Q0751 | GG | 25 | site:gov.gg meteorological climate | – |
| Q0752 | GG | 26 | site:gov.gg disaster risk insurance | – |
| Q0753 | GG | 27 | site:gov.gg occupational health safety | LA-831-E5A0D2C0E3AB LA-831-62C88028A9E5 |
| Q0754 | GG | 28 | site:gov.gg business continuity plan | – |
| Q0755 | GG | 29 | site:gov.gg disaster evaluation lessons learned | – |
| Q0756 | GG | 30 | site:gov.gg artificial intelligence strategy | – |
| Q0757 | IE | 4 | site:gov.ie crime statistics police | – |
| Q0758 | IE | 6 | site:gov.ie court judgments database | – |
| Q0759 | IE | 7 | site:gov.ie financial stability report | – |
| Q0760 | IE | 8 | site:gov.ie foreign affairs diplomatic protocol | – |
| Q0761 | IE | 11 | site:gov.ie railway transport plan | – |
| Q0762 | IE | 12 | site:gov.ie infrastructure resilience | – |
| Q0763 | IE | 13 | site:gov.ie environment monitoring pollution | – |
| Q0764 | IE | 16 | site:gov.ie telecommunications regulator | – |
| Q0765 | IE | 19 | site:gov.ie building code construction permits | – |
| Q0766 | IE | 20 | site:gov.ie event permit public gatherings safety | LA-372-DD04EE2737E2 LA-372-AB045755A727 LA-372-56BDD8F9336D LA-372-BD80694256FB LA-372-E28E639C2044 |
| Q0767 | IE | 22 | site:gov.ie media literacy fact checking | – |
| Q0768 | IE | 23 | site:gov.ie laws legislation gazette | – |
| Q0769 | IE | 25 | site:gov.ie meteorological climate | – |
| Q0770 | IE | 26 | site:gov.ie disaster risk insurance | – |
| Q0771 | IE | 29 | site:gov.ie disaster evaluation lessons learned | – |
| Q0772 | IM | 1 | site:gov.im community violence prevention | – |
| Q0773 | IM | 4 | site:gov.im crime statistics police | – |
| Q0774 | IM | 6 | site:gov.im court judgments database | – |
| Q0775 | IM | 8 | site:gov.im foreign affairs diplomatic protocol | – |
| Q0776 | IM | 11 | site:gov.im railway transport plan | – |
| Q0777 | IM | 15 | site:gov.im disaster emergency management | – |
| Q0778 | IM | 16 | site:gov.im telecommunications regulator | LA-833-121BF5EA3F50 |
| Q0779 | IM | 18 | site:gov.im water quality drinking | – |
| Q0780 | IM | 21 | site:gov.im disinformation false information | – |
| Q0781 | IM | 22 | site:gov.im media literacy fact checking | – |
| Q0782 | IM | 24 | site:gov.im population census | LA-833-3027BEADBD18 LA-833-DDB0A64EB23C LA-833-3341543DD5F7 |
| Q0783 | IM | 25 | site:gov.im meteorological climate | – |
| Q0784 | IM | 26 | site:gov.im disaster risk insurance | – |
| Q0785 | IM | 28 | site:gov.im business continuity plan | – |
| Q0786 | IM | 29 | site:gov.im disaster evaluation lessons learned | – |
| Q0787 | IM | 30 | site:gov.im artificial intelligence strategy | LA-833-A4424AE41981 LA-833-724AA705B014 |
| Q0788 | JE | 1 | site:gov.je community violence prevention | – |
| Q0789 | JE | 2 | site:gov.je election results commission | – |
| Q0790 | JE | 3 | site:gov.je labour disputes strikes | – |
| Q0791 | JE | 5 | site:gov.je company registry | – |
| Q0792 | JE | 6 | site:gov.je court judgments database | – |
| Q0793 | JE | 8 | site:gov.je foreign affairs diplomatic protocol | – |
| Q0794 | JE | 10 | site:gov.je maritime port authority | – |
| Q0795 | JE | 11 | site:gov.je railway transport plan | – |
| Q0796 | JE | 16 | site:gov.je telecommunications regulator | – |
| Q0797 | JE | 17 | site:gov.je customs trade statistics | – |
| Q0798 | JE | 19 | site:gov.je building code construction permits | – |
| Q0799 | JE | 21 | site:gov.je disinformation false information | – |
| Q0800 | JE | 22 | site:gov.je media literacy fact checking | – |
| Q0801 | JE | 26 | site:gov.je disaster risk insurance | – |
| Q0802 | JE | 27 | site:gov.je occupational health safety | LA-832-87A8C220B0BB LA-832-A90B50198BA8 LA-832-29078706C919 LA-832-19E82225D9A9 |
| Q0803 | JE | 29 | site:gov.je disaster evaluation lessons learned | – |
| Q0804 | GB | 2 | site:gov.uk election results commission | – |
| Q0805 | GB | 5 | site:gov.uk company registry | – |
| Q0806 | GB | 8 | site:gov.uk foreign affairs diplomatic protocol | – |
| Q0807 | GB | 12 | site:gov.uk infrastructure resilience | LA-826-08115250440C |
| Q0808 | GB | 16 | site:gov.uk telecommunications regulator | – |
| Q0809 | GB | 19 | site:gov.uk building code construction permits | – |
| Q0810 | GB | 20 | site:gov.uk event permit public gatherings safety | LA-826-C8E5FE2A48C3 LA-826-7A0338F6262A LA-826-F8A0B074E4D2 LA-826-CCE2B1EF1F36 LA-826-B001B83BB361 LA-826-737E17140CA6 LA-826-75800E30CDC5 LA-826-5B7E575D13BA |
| Q0811 | GB | 22 | site:gov.uk media literacy fact checking | LA-826-045FE14B721C LA-826-8D4EB6CE8A0E DX-090-72D20651A73 LA-826-ED9E7A1DE53B |
| Q0812 | GB | 25 | site:gov.uk meteorological climate | – |
| Q0813 | GB | 26 | site:gov.uk disaster risk insurance | – |
| Q0814 | GB | 29 | site:gov.uk disaster evaluation lessons learned | LA-826-6C8A9D1B126D |
| Q0815 | GI | 1 | site:gibraltar.gov.gi community violence prevention | – |
| Q0816 | GI | 3 | site:gibraltar.gov.gi labour disputes strikes | – |
| Q0817 | GI | 4 | site:gibraltar.gov.gi crime statistics police | – |
| Q0818 | GI | 7 | site:gibraltar.gov.gi financial stability report | – |
| Q0819 | GI | 8 | site:gibraltar.gov.gi foreign affairs diplomatic protocol | – |
| Q0820 | GI | 11 | site:gibraltar.gov.gi railway transport plan | – |
| Q0821 | GI | 12 | site:gibraltar.gov.gi infrastructure resilience | – |
| Q0822 | GI | 15 | site:gibraltar.gov.gi disaster emergency management | – |
| Q0823 | GI | 16 | site:gibraltar.gov.gi telecommunications regulator | LA-292-2C79CCC38515 |
| Q0824 | GI | 17 | site:gibraltar.gov.gi customs trade statistics | – |
| Q0825 | GI | 18 | site:gibraltar.gov.gi water quality drinking | LA-292-FBD8146E1A96 |
| Q0826 | GI | 19 | site:gibraltar.gov.gi building code construction permits | LA-292-29F6315C83C7 |
| Q0827 | GI | 20 | site:gibraltar.gov.gi event permit public gatherings safety | – |
| Q0828 | GI | 21 | site:gibraltar.gov.gi disinformation false information | LA-292-A0DC2646ED38 |
| Q0829 | GI | 22 | site:gibraltar.gov.gi media literacy fact checking | – |
| Q0830 | GI | 26 | site:gibraltar.gov.gi disaster risk insurance | – |
| Q0831 | GI | 27 | site:gibraltar.gov.gi occupational health safety | – |
| Q0832 | GI | 28 | site:gibraltar.gov.gi business continuity plan | – |
| Q0833 | GI | 29 | site:gibraltar.gov.gi disaster evaluation lessons learned | – |
| Q0834 | GI | 30 | site:gibraltar.gov.gi artificial intelligence strategy | – |
| Q0835 | MT | 1 | site:gov.mt community violence prevention | LA-470-6601862A5AC0 LA-470-8102B9683359 |
| Q0836 | MT | 5 | site:gov.mt company registry | – |
| Q0837 | MT | 7 | site:gov.mt financial stability report | – |
| Q0838 | MT | 10 | site:gov.mt maritime port authority | – |
| Q0839 | MT | 11 | site:gov.mt railway transport plan | – |
| Q0840 | MT | 12 | site:gov.mt infrastructure resilience | – |
| Q0841 | MT | 13 | site:gov.mt environment monitoring pollution | LA-470-2CFECA412B61 LA-470-000FA8FC33A9 |
| Q0842 | MT | 17 | site:gov.mt customs trade statistics | LA-470-D69B382CA4C5 |
| Q0843 | MT | 19 | site:gov.mt building code construction permits | LA-470-A271B2CBABBE |
| Q0844 | MT | 22 | site:gov.mt media literacy fact checking | LA-470-0A22FCE1E7EF LA-470-56F814F4E150 |
| Q0845 | MT | 26 | site:gov.mt disaster risk insurance | – |
| Q0846 | MT | 28 | site:gov.mt business continuity plan | LA-470-BFBDAE5479B8 |
| Q0847 | MT | 29 | site:gov.mt disaster evaluation lessons learned | – |
| Q0848 | AU | 1 | site:gov.au community violence prevention | – |
| Q0849 | AU | 10 | site:gov.au maritime port authority | – |
| Q0850 | AU | 11 | site:gov.au railway transport plan | – |
| Q0851 | AU | 22 | site:gov.au media literacy fact checking | LA-036-29940A0299FD LA-036-757E14653402 LA-036-EB91C7422466 LA-036-64423326AB2B |
| Q0852 | AU | 24 | site:gov.au population census | – |
| Q0853 | AU | 26 | site:gov.au disaster risk insurance | – |
| Q0854 | AU | 29 | site:gov.au disaster evaluation lessons learned | – |
| Q0855 | CX | 1 | site:gov.au Christmas Island community violence prevention | – |
| Q0856 | CX | 4 | site:gov.au Christmas Island crime statistics police | – |
| Q0857 | CX | 5 | site:gov.au Christmas Island company registry | – |
| Q0858 | CX | 6 | site:gov.au Christmas Island court judgments database | – |
| Q0859 | CX | 7 | site:gov.au Christmas Island financial stability report | – |
| Q0860 | CX | 8 | site:gov.au Christmas Island foreign affairs diplomatic protocol | – |
| Q0861 | CX | 10 | site:gov.au Christmas Island maritime port authority | – |
| Q0862 | CX | 11 | site:gov.au Christmas Island railway transport plan | – |
| Q0863 | CX | 12 | site:gov.au Christmas Island infrastructure resilience | – |
| Q0864 | CX | 13 | site:gov.au Christmas Island environment monitoring pollution | – |
| Q0865 | CX | 14 | site:gov.au Christmas Island public health surveillance | – |
| Q0866 | CX | 16 | site:gov.au Christmas Island telecommunications regulator | LA-162-D5761CBDCAC1 |
| Q0867 | CX | 20 | site:gov.au Christmas Island event permit public gatherings safety | – |
| Q0868 | CX | 21 | site:gov.au Christmas Island disinformation false information | – |
| Q0869 | CX | 22 | site:gov.au Christmas Island media literacy fact checking | – |
| Q0870 | CX | 25 | site:gov.au Christmas Island meteorological climate | – |
| Q0871 | CX | 26 | site:gov.au Christmas Island disaster risk insurance | – |
| Q0872 | CX | 27 | site:gov.au Christmas Island occupational health safety | – |
| Q0873 | CX | 29 | site:gov.au Christmas Island disaster evaluation lessons learned | – |
| Q0874 | CX | 30 | site:gov.au Christmas Island artificial intelligence strategy | – |
| Q0875 | CC | 2 | site:gov.au Cocos (Keeling) Islands election results commission | LA-166-0676FA455024 LA-166-CF70654A2AAA |
| Q0876 | CC | 3 | site:gov.au Cocos (Keeling) Islands labour disputes strikes | LA-166-CE35AD63FC07 |
| Q0877 | CC | 4 | site:gov.au Cocos (Keeling) Islands crime statistics police | – |
| Q0878 | CC | 5 | site:gov.au Cocos (Keeling) Islands company registry | – |
| Q0879 | CC | 6 | site:gov.au Cocos (Keeling) Islands court judgments database | – |
| Q0880 | CC | 7 | site:gov.au Cocos (Keeling) Islands financial stability report | – |
| Q0881 | CC | 8 | site:gov.au Cocos (Keeling) Islands foreign affairs diplomatic protocol | – |
| Q0882 | CC | 10 | site:gov.au Cocos (Keeling) Islands maritime port authority | – |
| Q0883 | CC | 11 | site:gov.au Cocos (Keeling) Islands railway transport plan | – |
| Q0884 | CC | 12 | site:gov.au Cocos (Keeling) Islands infrastructure resilience | – |
| Q0885 | CC | 13 | site:gov.au Cocos (Keeling) Islands environment monitoring pollution | – |
| Q0886 | CC | 14 | site:gov.au Cocos (Keeling) Islands public health surveillance | – |
| Q0887 | CC | 16 | site:gov.au Cocos (Keeling) Islands telecommunications regulator | – |
| Q0888 | CC | 19 | site:gov.au Cocos (Keeling) Islands building code construction permits | – |
| Q0889 | CC | 20 | site:gov.au Cocos (Keeling) Islands event permit public gatherings safety | – |
| Q0890 | CC | 21 | site:gov.au Cocos (Keeling) Islands disinformation false information | – |
| Q0891 | CC | 22 | site:gov.au Cocos (Keeling) Islands media literacy fact checking | – |
| Q0892 | CC | 25 | site:gov.au Cocos (Keeling) Islands meteorological climate | LA-166-D21D391AA9E5 |
| Q0893 | CC | 26 | site:gov.au Cocos (Keeling) Islands disaster risk insurance | – |
| Q0894 | CC | 27 | site:gov.au Cocos (Keeling) Islands occupational health safety | – |
| Q0895 | CC | 29 | site:gov.au Cocos (Keeling) Islands disaster evaluation lessons learned | – |
| Q0896 | CC | 30 | site:gov.au Cocos (Keeling) Islands artificial intelligence strategy | – |
| Q0897 | HM | 1 | site:antarctica.gov.au Heard Island and McDonald Islands community violence prevention | – |
| Q0898 | HM | 2 | site:antarctica.gov.au Heard Island and McDonald Islands election results commission | – |
| Q0899 | HM | 3 | site:antarctica.gov.au Heard Island and McDonald Islands labour disputes strikes | – |
| Q0900 | HM | 4 | site:antarctica.gov.au Heard Island and McDonald Islands crime statistics police | – |
| Q0901 | HM | 5 | site:antarctica.gov.au Heard Island and McDonald Islands company registry | – |
| Q0902 | HM | 6 | site:antarctica.gov.au Heard Island and McDonald Islands court judgments database | – |
| Q0903 | HM | 7 | site:antarctica.gov.au Heard Island and McDonald Islands financial stability report | – |
| Q0904 | HM | 8 | site:antarctica.gov.au Heard Island and McDonald Islands foreign affairs diplomatic protocol | – |
| Q0905 | HM | 10 | site:antarctica.gov.au Heard Island and McDonald Islands maritime port authority | – |
| Q0906 | HM | 11 | site:antarctica.gov.au Heard Island and McDonald Islands railway transport plan | – |
| Q0907 | HM | 12 | site:antarctica.gov.au Heard Island and McDonald Islands infrastructure resilience | – |
| Q0908 | HM | 15 | site:antarctica.gov.au Heard Island and McDonald Islands disaster emergency management | – |
| Q0909 | HM | 16 | site:antarctica.gov.au Heard Island and McDonald Islands telecommunications regulator | – |
| Q0910 | HM | 17 | site:antarctica.gov.au Heard Island and McDonald Islands customs trade statistics | – |
| Q0911 | HM | 18 | site:antarctica.gov.au Heard Island and McDonald Islands water quality drinking | – |
| Q0912 | HM | 19 | site:antarctica.gov.au Heard Island and McDonald Islands building code construction permits | – |
| Q0913 | HM | 20 | site:antarctica.gov.au Heard Island and McDonald Islands event permit public gatherings safety | – |
| Q0914 | HM | 21 | site:antarctica.gov.au Heard Island and McDonald Islands disinformation false information | – |
| Q0915 | HM | 22 | site:antarctica.gov.au Heard Island and McDonald Islands media literacy fact checking | – |
| Q0916 | HM | 24 | site:antarctica.gov.au Heard Island and McDonald Islands population census | – |
| Q0917 | HM | 26 | site:antarctica.gov.au Heard Island and McDonald Islands disaster risk insurance | – |
| Q0918 | HM | 27 | site:antarctica.gov.au Heard Island and McDonald Islands occupational health safety | – |
| Q0919 | HM | 28 | site:antarctica.gov.au Heard Island and McDonald Islands business continuity plan | – |
| Q0920 | HM | 29 | site:antarctica.gov.au Heard Island and McDonald Islands disaster evaluation lessons learned | – |
| Q0921 | HM | 30 | site:antarctica.gov.au Heard Island and McDonald Islands artificial intelligence strategy | – |
| Q0922 | NZ | 1 | site:govt.nz community violence prevention | LA-554-E0524893B84F LA-554-9B3882A5DA6F LA-554-B691A0E8AD80 |
| Q0923 | NZ | 2 | site:govt.nz election results commission | LA-554-A89A02BEBCE6 LA-554-B1719FE3C88A LA-554-FA37A9AA112E LA-554-4F726145FC68 |
| Q0924 | NZ | 5 | site:govt.nz company registry | – |
| Q0925 | NZ | 10 | site:govt.nz maritime port authority | – |
| Q0926 | NZ | 11 | site:govt.nz railway transport plan | – |
| Q0927 | NZ | 16 | site:govt.nz telecommunications regulator | LA-554-E493134E9554 |
| Q0928 | NZ | 18 | site:govt.nz water quality drinking | LA-554-30F34BE32ADA LA-554-8CC84959A634 LA-554-4B98C17D0A54 LA-554-74E1186725E7 LA-554-2C5FE548999F |
| Q0929 | NZ | 24 | site:govt.nz population census | – |
| Q0930 | NF | 1 | site:gov.au Norfolk Island community violence prevention | – |
| Q0931 | NF | 3 | site:gov.au Norfolk Island labour disputes strikes | – |
| Q0932 | NF | 4 | site:gov.au Norfolk Island crime statistics police | – |
| Q0933 | NF | 5 | site:gov.au Norfolk Island company registry | – |
| Q0934 | NF | 6 | site:gov.au Norfolk Island court judgments database | LA-574-442F26614B27 |
| Q0935 | NF | 7 | site:gov.au Norfolk Island financial stability report | – |
| Q0936 | NF | 8 | site:gov.au Norfolk Island foreign affairs diplomatic protocol | – |
| Q0937 | NF | 10 | site:gov.au Norfolk Island maritime port authority | – |
| Q0938 | NF | 11 | site:gov.au Norfolk Island railway transport plan | – |
| Q0939 | NF | 12 | site:gov.au Norfolk Island infrastructure resilience | – |
| Q0940 | NF | 17 | site:gov.au Norfolk Island customs trade statistics | – |
| Q0941 | NF | 19 | site:gov.au Norfolk Island building code construction permits | – |
| Q0942 | NF | 20 | site:gov.au Norfolk Island event permit public gatherings safety | LA-574-1FAAFA500F5F |
| Q0943 | NF | 21 | site:gov.au Norfolk Island disinformation false information | – |
| Q0944 | NF | 22 | site:gov.au Norfolk Island media literacy fact checking | – |
| Q0945 | NF | 26 | site:gov.au Norfolk Island disaster risk insurance | – |
| Q0946 | NF | 29 | site:gov.au Norfolk Island disaster evaluation lessons learned | – |
| Q0947 | NF | 30 | site:gov.au Norfolk Island artificial intelligence strategy | – |
| Q0948 | FJ | 1 | site:gov.fj community violence prevention | – |
| Q0949 | FJ | 3 | site:gov.fj labour disputes strikes | – |
| Q0950 | FJ | 11 | site:gov.fj railway transport plan | – |
| Q0951 | FJ | 20 | site:gov.fj event permit public gatherings safety | – |
| Q0952 | FJ | 22 | site:gov.fj media literacy fact checking | – |
| Q0953 | FJ | 25 | site:gov.fj meteorological climate | LA-242-8541D6EB0B7B LA-242-4C618E792767 LA-242-970B5C25E5DE LA-242-78A7B82247AA |
| Q0954 | FJ | 26 | site:gov.fj disaster risk insurance | LA-242-78A7B82247AA LA-242-D3A7288E086C |
| Q0955 | PG | 1 | site:gov.pg community violence prevention | LA-598-BDDBDAA1BBC0 |
| Q0956 | PG | 2 | site:gov.pg election results commission | – |
| Q0957 | PG | 8 | site:gov.pg foreign affairs diplomatic protocol | LA-598-39EE09489B71 |
| Q0958 | PG | 10 | site:gov.pg maritime port authority | – |
| Q0959 | PG | 11 | site:gov.pg railway transport plan | LA-598-B066776B079E LA-598-B078451FE372 LA-598-2933169B7466 |
| Q0960 | PG | 12 | site:gov.pg infrastructure resilience | LA-598-3755F40987CC |
| Q0961 | PG | 13 | site:gov.pg environment monitoring pollution | – |
| Q0962 | PG | 19 | site:gov.pg building code construction permits | – |
| Q0963 | PG | 20 | site:gov.pg event permit public gatherings safety | – |
| Q0964 | PG | 28 | site:gov.pg business continuity plan | LA-598-F6FCEFB4123A |
| Q0965 | PG | 29 | site:gov.pg disaster evaluation lessons learned | – |
| Q0966 | SB | 3 | site:gov.sb labour disputes strikes | – |
| Q0967 | SB | 6 | site:gov.sb court judgments database | – |
| Q0968 | SB | 7 | site:gov.sb financial stability report | – |
| Q0969 | SB | 8 | site:gov.sb foreign affairs diplomatic protocol | – |
| Q0970 | SB | 11 | site:gov.sb railway transport plan | – |
| Q0971 | SB | 13 | site:gov.sb environment monitoring pollution | – |
| Q0972 | SB | 19 | site:gov.sb building code construction permits | LA-090-28AEB6B65264 LA-090-B4E894E41EEB |
| Q0973 | SB | 20 | site:gov.sb event permit public gatherings safety | – |
| Q0974 | SB | 28 | site:gov.sb business continuity plan | – |
| Q0975 | VU | 1 | site:gov.vu community violence prevention | – |
| Q0976 | VU | 3 | site:gov.vu labour disputes strikes | – |
| Q0977 | VU | 4 | site:gov.vu crime statistics police | – |
| Q0978 | VU | 5 | site:gov.vu company registry | – |
| Q0979 | VU | 7 | site:gov.vu financial stability report | LA-548-9762C553BCE2 |
| Q0980 | VU | 10 | site:gov.vu maritime port authority | – |
| Q0981 | VU | 11 | site:gov.vu railway transport plan | – |
| Q0982 | VU | 13 | site:gov.vu environment monitoring pollution | LA-548-C0494C6F488E |
| Q0983 | VU | 16 | site:gov.vu telecommunications regulator | – |
| Q0984 | VU | 20 | site:gov.vu event permit public gatherings safety | – |
| Q0985 | VU | 22 | site:gov.vu media literacy fact checking | – |
| Q0986 | VU | 23 | site:gov.vu laws legislation gazette | LA-548-6129046E37A4 |
| Q0987 | VU | 24 | site:gov.vu population census | LA-548-98AE77AD59AC |
| Q0988 | VU | 25 | site:gov.vu meteorological climate | LA-548-5606E2999419 LA-548-3E90DE400D23 |
| Q0989 | VU | 28 | site:gov.vu business continuity plan | LA-548-7E521E31239E |
| Q0990 | GU | 1 | site:guam.gov community violence prevention | – |
| Q0991 | GU | 3 | site:guam.gov labour disputes strikes | – |
| Q0992 | GU | 5 | site:guam.gov company registry | – |
| Q0993 | GU | 7 | site:guam.gov financial stability report | – |
| Q0994 | GU | 8 | site:guam.gov foreign affairs diplomatic protocol | – |
| Q0995 | GU | 10 | site:guam.gov maritime port authority | – |
| Q0996 | GU | 11 | site:guam.gov railway transport plan | – |
| Q0997 | GU | 12 | site:guam.gov infrastructure resilience | – |
| Q0998 | GU | 16 | site:guam.gov telecommunications regulator | – |
| Q0999 | GU | 17 | site:guam.gov customs trade statistics | – |
| Q1000 | GU | 20 | site:guam.gov event permit public gatherings safety | – |
| Q1001 | GU | 21 | site:guam.gov disinformation false information | – |
| Q1002 | GU | 22 | site:guam.gov media literacy fact checking | – |
| Q1003 | GU | 23 | site:guam.gov laws legislation gazette | LA-316-1E2277197233 LA-316-EEFF22372803 LA-316-A958BFB0984C |
| Q1004 | GU | 26 | site:guam.gov disaster risk insurance | – |
| Q1005 | GU | 29 | site:guam.gov disaster evaluation lessons learned | – |
| Q1006 | GU | 30 | site:guam.gov artificial intelligence strategy | – |
| Q1007 | KI | 1 | site:gov.ki community violence prevention | LA-296-B59FB38AB4AA |
| Q1008 | KI | 3 | site:gov.ki labour disputes strikes | – |
| Q1009 | KI | 7 | site:gov.ki financial stability report | – |
| Q1010 | KI | 11 | site:gov.ki railway transport plan | – |
| Q1011 | KI | 13 | site:gov.ki environment monitoring pollution | – |
| Q1012 | KI | 17 | site:gov.ki customs trade statistics | – |
| Q1013 | KI | 20 | site:gov.ki event permit public gatherings safety | – |
| Q1014 | KI | 21 | site:gov.ki disinformation false information | – |
| Q1015 | KI | 22 | site:gov.ki media literacy fact checking | – |
| Q1016 | KI | 26 | site:gov.ki disaster risk insurance | – |
| Q1017 | KI | 28 | site:gov.ki business continuity plan | – |
| Q1018 | KI | 29 | site:gov.ki disaster evaluation lessons learned | LA-296-6C94C13C8643 |
| Q1019 | MH | 1 | site:gov.mh community violence prevention | – |
| Q1020 | MH | 3 | site:gov.mh labour disputes strikes | – |
| Q1021 | MH | 4 | site:gov.mh crime statistics police | – |
| Q1022 | MH | 5 | site:gov.mh company registry | – |
| Q1023 | MH | 8 | site:gov.mh foreign affairs diplomatic protocol | – |
| Q1024 | MH | 11 | site:gov.mh railway transport plan | – |
| Q1025 | MH | 13 | site:gov.mh environment monitoring pollution | – |
| Q1026 | MH | 17 | site:gov.mh customs trade statistics | – |
| Q1027 | MH | 19 | site:gov.mh building code construction permits | – |
| Q1028 | MH | 20 | site:gov.mh event permit public gatherings safety | – |
| Q1029 | MH | 21 | site:gov.mh disinformation false information | – |
| Q1030 | MH | 22 | site:gov.mh media literacy fact checking | – |
| Q1031 | MH | 23 | site:gov.mh laws legislation gazette | LA-584-A4340AAD2CD9 |
| Q1032 | MH | 24 | site:gov.mh population census | LA-584-E2357CEABAB8 |
| Q1033 | MH | 27 | site:gov.mh occupational health safety | – |
| Q1034 | MH | 28 | site:gov.mh business continuity plan | – |
| Q1035 | FM | 3 | site:gov.fm labour disputes strikes | – |
| Q1036 | FM | 4 | site:gov.fm crime statistics police | – |
| Q1037 | FM | 5 | site:gov.fm company registry | – |
| Q1038 | FM | 6 | site:gov.fm court judgments database | – |
| Q1039 | FM | 7 | site:gov.fm financial stability report | – |
| Q1040 | FM | 8 | site:gov.fm foreign affairs diplomatic protocol | – |
| Q1041 | FM | 11 | site:gov.fm railway transport plan | – |
| Q1042 | FM | 12 | site:gov.fm infrastructure resilience | – |
| Q1043 | FM | 17 | site:gov.fm customs trade statistics | – |
| Q1044 | FM | 19 | site:gov.fm building code construction permits | – |
| Q1045 | FM | 20 | site:gov.fm event permit public gatherings safety | – |
| Q1046 | FM | 21 | site:gov.fm disinformation false information | – |
| Q1047 | FM | 22 | site:gov.fm media literacy fact checking | – |
| Q1048 | FM | 23 | site:gov.fm laws legislation gazette | LA-583-3BFE83B898F6 LA-583-BF6F5C1F5AD0 LA-583-D54C4A32B6A5 LA-583-11D8A9742E96 |
| Q1049 | FM | 26 | site:gov.fm disaster risk insurance | – |
| Q1050 | FM | 27 | site:gov.fm occupational health safety | – |
| Q1051 | FM | 28 | site:gov.fm business continuity plan | – |
| Q1052 | FM | 29 | site:gov.fm disaster evaluation lessons learned | – |
| Q1053 | NR | 1 | site:gov.nr community violence prevention | LA-520-731484FEEC3F |
| Q1054 | NR | 3 | site:gov.nr labour disputes strikes | – |
| Q1055 | NR | 4 | site:gov.nr crime statistics police | – |
| Q1056 | NR | 11 | site:gov.nr railway transport plan | – |
| Q1057 | NR | 12 | site:gov.nr infrastructure resilience | – |
| Q1058 | NR | 13 | site:gov.nr environment monitoring pollution | – |
| Q1059 | NR | 20 | site:gov.nr event permit public gatherings safety | – |
| Q1060 | NR | 21 | site:gov.nr disinformation false information | – |
| Q1061 | NR | 22 | site:gov.nr media literacy fact checking | – |
| Q1062 | NR | 26 | site:gov.nr disaster risk insurance | – |
| Q1063 | NR | 27 | site:gov.nr occupational health safety | – |
| Q1064 | NR | 28 | site:gov.nr business continuity plan | – |
| Q1065 | NR | 29 | site:gov.nr disaster evaluation lessons learned | – |
| Q1066 | NR | 30 | site:gov.nr artificial intelligence strategy | – |
| Q1067 | MP | 1 | site:gov.mp community violence prevention | – |
| Q1068 | MP | 3 | site:gov.mp labour disputes strikes | – |
| Q1069 | MP | 4 | site:gov.mp crime statistics police | – |
| Q1070 | MP | 5 | site:gov.mp company registry | – |
| Q1071 | MP | 7 | site:gov.mp financial stability report | – |
| Q1072 | MP | 8 | site:gov.mp foreign affairs diplomatic protocol | – |
| Q1073 | MP | 11 | site:gov.mp railway transport plan | – |
| Q1074 | MP | 12 | site:gov.mp infrastructure resilience | – |
| Q1075 | MP | 14 | site:gov.mp public health surveillance | – |
| Q1076 | MP | 15 | site:gov.mp disaster emergency management | LA-580-A33E16D55CA9 LA-580-81965745AB0C |
| Q1077 | MP | 16 | site:gov.mp telecommunications regulator | – |
| Q1078 | MP | 17 | site:gov.mp customs trade statistics | – |
| Q1079 | MP | 19 | site:gov.mp building code construction permits | LA-580-D41DEB708AD5 |
| Q1080 | MP | 20 | site:gov.mp event permit public gatherings safety | – |
| Q1081 | MP | 21 | site:gov.mp disinformation false information | – |
| Q1082 | MP | 22 | site:gov.mp media literacy fact checking | – |
| Q1083 | MP | 23 | site:gov.mp laws legislation gazette | – |
| Q1084 | MP | 24 | site:gov.mp population census | – |
| Q1085 | MP | 26 | site:gov.mp disaster risk insurance | – |
| Q1086 | MP | 27 | site:gov.mp occupational health safety | – |
| Q1087 | MP | 28 | site:gov.mp business continuity plan | – |
| Q1088 | MP | 29 | site:gov.mp disaster evaluation lessons learned | LA-580-81965745AB0C |
| Q1089 | MP | 30 | site:gov.mp artificial intelligence strategy | – |
| Q1090 | PW | 1 | site:palaugov.pw community violence prevention | – |
| Q1091 | PW | 3 | site:palaugov.pw labour disputes strikes | – |
| Q1092 | PW | 5 | site:palaugov.pw company registry | – |
| Q1093 | PW | 8 | site:palaugov.pw foreign affairs diplomatic protocol | – |
| Q1094 | PW | 11 | site:palaugov.pw railway transport plan | – |
| Q1095 | PW | 12 | site:palaugov.pw infrastructure resilience | – |
| Q1096 | PW | 13 | site:palaugov.pw environment monitoring pollution | – |
| Q1097 | PW | 16 | site:palaugov.pw telecommunications regulator | LA-585-EEC24D83DC95 LA-585-6AFE1F0DFB7A |
| Q1098 | PW | 17 | site:palaugov.pw customs trade statistics | LA-585-96199E717DE2 |
| Q1099 | PW | 19 | site:palaugov.pw building code construction permits | – |
| Q1100 | PW | 20 | site:palaugov.pw event permit public gatherings safety | – |
| Q1101 | PW | 21 | site:palaugov.pw disinformation false information | – |
| Q1102 | PW | 22 | site:palaugov.pw media literacy fact checking | – |
| Q1103 | PW | 23 | site:palaugov.pw laws legislation gazette | LA-585-3CC33FBED969 |
| Q1104 | PW | 24 | site:palaugov.pw population census | LA-585-1B7C1315FBF6 |
| Q1105 | PW | 25 | site:palaugov.pw meteorological climate | – |
| Q1106 | PW | 26 | site:palaugov.pw disaster risk insurance | – |
| Q1107 | PW | 27 | site:palaugov.pw occupational health safety | – |
| Q1108 | PW | 28 | site:palaugov.pw business continuity plan | – |
| Q1109 | PW | 30 | site:palaugov.pw artificial intelligence strategy | – |
| Q1110 | UM | 1 | site:fws.gov United States Minor Outlying Islands community violence prevention | – |
| Q1111 | UM | 2 | site:fws.gov United States Minor Outlying Islands election results commission | – |
| Q1112 | UM | 3 | site:fws.gov United States Minor Outlying Islands labour disputes strikes | – |
| Q1113 | UM | 4 | site:fws.gov United States Minor Outlying Islands crime statistics police | – |
| Q1114 | UM | 5 | site:fws.gov United States Minor Outlying Islands company registry | – |
| Q1115 | UM | 6 | site:fws.gov United States Minor Outlying Islands court judgments database | – |
| Q1116 | UM | 7 | site:fws.gov United States Minor Outlying Islands financial stability report | – |
| Q1117 | UM | 8 | site:fws.gov United States Minor Outlying Islands foreign affairs diplomatic protocol | – |
| Q1118 | UM | 11 | site:fws.gov United States Minor Outlying Islands railway transport plan | – |
| Q1119 | UM | 12 | site:fws.gov United States Minor Outlying Islands infrastructure resilience | – |
| Q1120 | UM | 14 | site:fws.gov United States Minor Outlying Islands public health surveillance | – |
| Q1121 | UM | 15 | site:fws.gov United States Minor Outlying Islands disaster emergency management | – |
| Q1122 | UM | 16 | site:fws.gov United States Minor Outlying Islands telecommunications regulator | – |
| Q1123 | UM | 18 | site:fws.gov United States Minor Outlying Islands water quality drinking | – |
| Q1124 | UM | 19 | site:fws.gov United States Minor Outlying Islands building code construction permits | – |
| Q1125 | UM | 20 | site:fws.gov United States Minor Outlying Islands event permit public gatherings safety | – |
| Q1126 | UM | 21 | site:fws.gov United States Minor Outlying Islands disinformation false information | – |
| Q1127 | UM | 22 | site:fws.gov United States Minor Outlying Islands media literacy fact checking | – |
| Q1128 | UM | 23 | site:fws.gov United States Minor Outlying Islands laws legislation gazette | – |
| Q1129 | UM | 24 | site:fws.gov United States Minor Outlying Islands population census | – |
| Q1130 | UM | 25 | site:fws.gov United States Minor Outlying Islands meteorological climate | – |
| Q1131 | UM | 26 | site:fws.gov United States Minor Outlying Islands disaster risk insurance | – |
| Q1132 | UM | 27 | site:fws.gov United States Minor Outlying Islands occupational health safety | – |
| Q1133 | UM | 28 | site:fws.gov United States Minor Outlying Islands business continuity plan | – |
| Q1134 | UM | 29 | site:fws.gov United States Minor Outlying Islands disaster evaluation lessons learned | LA-581-C128AB7D975A |
| Q1135 | UM | 30 | site:fws.gov United States Minor Outlying Islands artificial intelligence strategy | – |
| Q1136 | AS | 1 | site:gov.as community violence prevention | – |
| Q1137 | AS | 2 | site:gov.as election results commission | – |
| Q1138 | AS | 3 | site:gov.as labour disputes strikes | – |
| Q1139 | AS | 4 | site:gov.as crime statistics police | – |
| Q1140 | AS | 5 | site:gov.as company registry | – |
| Q1141 | AS | 7 | site:gov.as financial stability report | – |
| Q1142 | AS | 8 | site:gov.as foreign affairs diplomatic protocol | – |
| Q1143 | AS | 11 | site:gov.as railway transport plan | – |
| Q1144 | AS | 12 | site:gov.as infrastructure resilience | – |
| Q1145 | AS | 13 | site:gov.as environment monitoring pollution | – |
| Q1146 | AS | 15 | site:gov.as disaster emergency management | LA-016-CC9D81B68DFE |
| Q1147 | AS | 16 | site:gov.as telecommunications regulator | – |
| Q1148 | AS | 17 | site:gov.as customs trade statistics | – |
| Q1149 | AS | 18 | site:gov.as water quality drinking | – |
| Q1150 | AS | 19 | site:gov.as building code construction permits | – |
| Q1151 | AS | 20 | site:gov.as event permit public gatherings safety | – |
| Q1152 | AS | 21 | site:gov.as disinformation false information | – |
| Q1153 | AS | 22 | site:gov.as media literacy fact checking | – |
| Q1154 | AS | 23 | site:gov.as laws legislation gazette | – |
| Q1155 | AS | 24 | site:gov.as population census | LA-016-A7A209D88BA8 |
| Q1156 | AS | 26 | site:gov.as disaster risk insurance | – |
| Q1157 | AS | 27 | site:gov.as occupational health safety | – |
| Q1158 | AS | 28 | site:gov.as business continuity plan | – |
| Q1159 | AS | 29 | site:gov.as disaster evaluation lessons learned | – |
| Q1160 | AS | 30 | site:gov.as artificial intelligence strategy | – |
| Q1161 | CK | 1 | site:gov.ck community violence prevention | – |
| Q1162 | CK | 3 | site:gov.ck labour disputes strikes | – |
| Q1163 | CK | 4 | site:gov.ck crime statistics police | – |
| Q1164 | CK | 7 | site:gov.ck financial stability report | – |
| Q1165 | CK | 11 | site:gov.ck railway transport plan | – |
| Q1166 | CK | 13 | site:gov.ck environment monitoring pollution | – |
| Q1167 | CK | 16 | site:gov.ck telecommunications regulator | LA-184-15CE07E44050 LA-184-355508376C72 |
| Q1168 | CK | 20 | site:gov.ck event permit public gatherings safety | – |
| Q1169 | CK | 22 | site:gov.ck media literacy fact checking | – |
| Q1170 | CK | 25 | site:gov.ck meteorological climate | – |
| Q1171 | CK | 28 | site:gov.ck business continuity plan | LA-184-4ACA77B8F4DA |
| Q1172 | CK | 29 | site:gov.ck disaster evaluation lessons learned | – |
| Q1173 | NU | 1 | site:gov.nu community violence prevention | – |
| Q1174 | NU | 3 | site:gov.nu labour disputes strikes | – |
| Q1175 | NU | 4 | site:gov.nu crime statistics police | – |
| Q1176 | NU | 5 | site:gov.nu company registry | LA-570-97A7BA1EA524 LA-570-5DA73560CCB3 |
| Q1177 | NU | 6 | site:gov.nu court judgments database | – |
| Q1178 | NU | 11 | site:gov.nu railway transport plan | – |
| Q1179 | NU | 12 | site:gov.nu infrastructure resilience | – |
| Q1180 | NU | 13 | site:gov.nu environment monitoring pollution | LA-570-00CD3E29A554 |
| Q1181 | NU | 17 | site:gov.nu customs trade statistics | – |
| Q1182 | NU | 20 | site:gov.nu event permit public gatherings safety | – |
| Q1183 | NU | 21 | site:gov.nu disinformation false information | – |
| Q1184 | NU | 22 | site:gov.nu media literacy fact checking | – |
| Q1185 | NU | 26 | site:gov.nu disaster risk insurance | – |
| Q1186 | NU | 27 | site:gov.nu occupational health safety | – |
| Q1187 | NU | 28 | site:gov.nu business continuity plan | – |
| Q1188 | NU | 29 | site:gov.nu disaster evaluation lessons learned | – |
| Q1189 | PN | 1 | site:government.pn community violence prevention | – |
| Q1190 | PN | 2 | site:government.pn election results commission | – |
| Q1191 | PN | 3 | site:government.pn labour disputes strikes | – |
| Q1192 | PN | 4 | site:government.pn crime statistics police | – |
| Q1193 | PN | 5 | site:government.pn company registry | – |
| Q1194 | PN | 7 | site:government.pn financial stability report | – |
| Q1195 | PN | 8 | site:government.pn foreign affairs diplomatic protocol | – |
| Q1196 | PN | 11 | site:government.pn railway transport plan | – |
| Q1197 | PN | 12 | site:government.pn infrastructure resilience | – |
| Q1198 | PN | 13 | site:government.pn environment monitoring pollution | – |
| Q1199 | PN | 15 | site:government.pn disaster emergency management | – |
| Q1200 | PN | 16 | site:government.pn telecommunications regulator | – |
| Q1201 | PN | 18 | site:government.pn water quality drinking | – |
| Q1202 | PN | 19 | site:government.pn building code construction permits | – |
| Q1203 | PN | 20 | site:government.pn event permit public gatherings safety | – |
| Q1204 | PN | 21 | site:government.pn disinformation false information | – |
| Q1205 | PN | 22 | site:government.pn media literacy fact checking | – |
| Q1206 | PN | 25 | site:government.pn meteorological climate | – |
| Q1207 | PN | 26 | site:government.pn disaster risk insurance | – |
| Q1208 | PN | 27 | site:government.pn occupational health safety | – |
| Q1209 | PN | 28 | site:government.pn business continuity plan | – |
| Q1210 | PN | 29 | site:government.pn disaster evaluation lessons learned | – |
| Q1211 | PN | 30 | site:government.pn artificial intelligence strategy | – |
| Q1212 | WS | 3 | site:gov.ws labour disputes strikes | – |
| Q1213 | WS | 4 | site:gov.ws crime statistics police | – |
| Q1214 | WS | 11 | site:gov.ws railway transport plan | – |
| Q1215 | WS | 12 | site:gov.ws infrastructure resilience | – |
| Q1216 | WS | 13 | site:gov.ws environment monitoring pollution | – |
| Q1217 | WS | 16 | site:gov.ws telecommunications regulator | LA-882-E610DFD30282 LA-882-E43542F05AEF LA-882-498ABE4DA0D5 |
| Q1218 | WS | 20 | site:gov.ws event permit public gatherings safety | – |
| Q1219 | WS | 21 | site:gov.ws disinformation false information | LA-882-FDFC76C7F9FF |
| Q1220 | WS | 22 | site:gov.ws media literacy fact checking | – |
| Q1221 | WS | 28 | site:gov.ws business continuity plan | – |
| Q1222 | TK | 1 | site:tokelau.org.nz community violence prevention | LA-772-DD99AB06EB8D |
| Q1223 | TK | 3 | site:tokelau.org.nz labour disputes strikes | – |
| Q1224 | TK | 4 | site:tokelau.org.nz crime statistics police | – |
| Q1225 | TK | 5 | site:tokelau.org.nz company registry | – |
| Q1226 | TK | 7 | site:tokelau.org.nz financial stability report | – |
| Q1227 | TK | 11 | site:tokelau.org.nz railway transport plan | – |
| Q1228 | TK | 12 | site:tokelau.org.nz infrastructure resilience | – |
| Q1229 | TK | 13 | site:tokelau.org.nz environment monitoring pollution | – |
| Q1230 | TK | 17 | site:tokelau.org.nz customs trade statistics | LA-772-153BC36A3B19 |
| Q1231 | TK | 19 | site:tokelau.org.nz building code construction permits | LA-772-FDB6DE57F7FD |
| Q1232 | TK | 20 | site:tokelau.org.nz event permit public gatherings safety | – |
| Q1233 | TK | 21 | site:tokelau.org.nz disinformation false information | – |
| Q1234 | TK | 22 | site:tokelau.org.nz media literacy fact checking | – |
| Q1235 | TK | 26 | site:tokelau.org.nz disaster risk insurance | – |
| Q1236 | TK | 27 | site:tokelau.org.nz occupational health safety | – |
| Q1237 | TK | 28 | site:tokelau.org.nz business continuity plan | – |
| Q1238 | TK | 29 | site:tokelau.org.nz disaster evaluation lessons learned | – |
| Q1239 | TK | 30 | site:tokelau.org.nz artificial intelligence strategy | – |
| Q1240 | TO | 1 | site:gov.to community violence prevention | – |
| Q1241 | TO | 3 | site:gov.to labour disputes strikes | – |
| Q1242 | TO | 4 | site:gov.to crime statistics police | – |
| Q1243 | TO | 5 | site:gov.to company registry | LA-776-E2E0E0E23E0B |
| Q1244 | TO | 7 | site:gov.to financial stability report | – |
| Q1245 | TO | 11 | site:gov.to railway transport plan | – |
| Q1246 | TO | 13 | site:gov.to environment monitoring pollution | – |
| Q1247 | TO | 18 | site:gov.to water quality drinking | – |
| Q1248 | TO | 20 | site:gov.to event permit public gatherings safety | – |
| Q1249 | TO | 21 | site:gov.to disinformation false information | – |
| Q1250 | TO | 22 | site:gov.to media literacy fact checking | – |
| Q1251 | TO | 27 | site:gov.to occupational health safety | – |
| Q1252 | TO | 28 | site:gov.to business continuity plan | – |
| Q1253 | TV | 3 | site:gov.tv labour disputes strikes | – |
| Q1254 | TV | 4 | site:gov.tv crime statistics police | – |
| Q1255 | TV | 5 | site:gov.tv company registry | – |
| Q1256 | TV | 6 | site:gov.tv court judgments database | LA-798-F27F5BFBC39F |
| Q1257 | TV | 8 | site:gov.tv foreign affairs diplomatic protocol | – |
| Q1258 | TV | 11 | site:gov.tv railway transport plan | – |
| Q1259 | TV | 12 | site:gov.tv infrastructure resilience | – |
| Q1260 | TV | 13 | site:gov.tv environment monitoring pollution | LA-798-0E0445BC92A4 |
| Q1261 | TV | 19 | site:gov.tv building code construction permits | – |
| Q1262 | TV | 20 | site:gov.tv event permit public gatherings safety | – |
| Q1263 | TV | 21 | site:gov.tv disinformation false information | – |
| Q1264 | TV | 22 | site:gov.tv media literacy fact checking | – |
| Q1265 | TV | 26 | site:gov.tv disaster risk insurance | – |
| Q1266 | TV | 27 | site:gov.tv occupational health safety | – |
| Q1267 | TV | 28 | site:gov.tv business continuity plan | – |
| Q1268 | TV | 29 | site:gov.tv disaster evaluation lessons learned | – |
| Q1269 | TV | 30 | site:gov.tv artificial intelligence strategy | – |
| Q1270 | DZ | 1 | site:gov.dz prévention des violences sécurité | – |
| Q1271 | DZ | 4 | site:gov.dz statistiques criminalité police | – |
| Q1272 | DZ | 10 | site:gov.dz autorité portuaire maritime | LA-012-5FC69886E510 |
| Q1273 | DZ | 12 | site:gov.dz résilience infrastructures | – |
| Q1274 | DZ | 13 | site:gov.dz surveillance pollution environnement | – |
| Q1275 | DZ | 19 | site:gov.dz permis construire réglementation bâtiment | – |
| Q1276 | DZ | 20 | site:gov.dz autorisation manifestation sécurité événements | – |
| Q1277 | DZ | 21 | site:gov.dz désinformation fausses nouvelles | – |
| Q1278 | DZ | 22 | site:gov.dz éducation médias vérification information | – |
| Q1279 | DZ | 23 | site:gov.dz journal officiel lois | – |
| Q1280 | DZ | 28 | site:gov.dz plan continuité activité | – |
| Q1281 | DZ | 29 | site:gov.dz retour expérience catastrophes inondations | – |
| Q1282 | DZ | 30 | site:gov.dz stratégie intelligence artificielle | LA-012-2486799BA71C |
| Q1283 | MA | 1 | site:gov.ma prévention des violences sécurité | – |
| Q1284 | MA | 3 | site:gov.ma conflits collectifs grèves travail | – |
| Q1285 | MA | 5 | site:gov.ma registre commerce sociétés | LA-504-28E146C5F580 LA-504-D36CB808D4F7 |
| Q1286 | MA | 8 | site:gov.ma affaires étrangères protocole diplomatique | – |
| Q1287 | MA | 10 | site:gov.ma autorité portuaire maritime | – |
| Q1288 | MA | 11 | site:gov.ma transport ferroviaire chemins de fer | – |
| Q1289 | MA | 12 | site:gov.ma résilience infrastructures | – |
| Q1290 | MA | 16 | site:gov.ma régulation télécommunications | LA-504-33A704BAFB35 LA-504-3335C335812D LA-504-AF0FBBAFCE8F |
| Q1291 | MA | 19 | site:gov.ma permis construire réglementation bâtiment | LA-504-45B38F85A5B9 |
| Q1292 | MA | 20 | site:gov.ma autorisation manifestation sécurité événements | – |
| Q1293 | MA | 21 | site:gov.ma désinformation fausses nouvelles | – |
| Q1294 | MA | 22 | site:gov.ma éducation médias vérification information | – |
| Q1295 | MA | 28 | site:gov.ma plan continuité activité | LA-504-0FCA80E331D0 |
| Q1296 | MA | 29 | site:gov.ma retour expérience catastrophes inondations | – |
| Q1297 | TN | 4 | site:gov.tn statistiques criminalité police | – |
| Q1298 | TN | 6 | site:gov.tn jurisprudence décisions justice | – |
| Q1299 | TN | 8 | site:gov.tn affaires étrangères protocole diplomatique | – |
| Q1300 | TN | 10 | site:gov.tn autorité portuaire maritime | – |
| Q1301 | TN | 11 | site:gov.tn transport ferroviaire chemins de fer | – |
| Q1302 | TN | 12 | site:gov.tn résilience infrastructures | – |
| Q1303 | TN | 16 | site:gov.tn régulation télécommunications | – |
| Q1304 | TN | 19 | site:gov.tn permis construire réglementation bâtiment | LA-788-518BB0B4F01E |
| Q1305 | TN | 20 | site:gov.tn autorisation manifestation sécurité événements | LA-788-FC6946400EC8 |
| Q1306 | TN | 21 | site:gov.tn désinformation fausses nouvelles | – |
| Q1307 | TN | 22 | site:gov.tn éducation médias vérification information | – |
| Q1308 | TN | 24 | site:gov.tn recensement population | – |
| Q1309 | TN | 28 | site:gov.tn plan continuité activité | – |
| Q1310 | TN | 29 | site:gov.tn retour expérience catastrophes inondations | – |
| Q1311 | BI | 3 | site:gov.bi conflits collectifs grèves travail | – |
| Q1312 | BI | 4 | site:gov.bi statistiques criminalité police | LA-108-174D3D04E8BF |
| Q1313 | BI | 5 | site:gov.bi registre commerce sociétés | – |
| Q1314 | BI | 8 | site:gov.bi affaires étrangères protocole diplomatique | LA-108-BA055FC76560 LA-108-8C8F4BED2C37 |
| Q1315 | BI | 13 | site:gov.bi surveillance pollution environnement | LA-108-CDA5F018C0F5 |
| Q1316 | BI | 19 | site:gov.bi permis construire réglementation bâtiment | LA-108-65A752909929 LA-108-43970C9C6640 |
| Q1317 | BI | 20 | site:gov.bi autorisation manifestation sécurité événements | – |
| Q1318 | BI | 21 | site:gov.bi désinformation fausses nouvelles | LA-108-591BF55E3189 |
| Q1319 | BI | 22 | site:gov.bi éducation médias vérification information | – |
| Q1320 | BI | 26 | site:gov.bi assurance risques catastrophes | – |
| Q1321 | BI | 27 | site:gov.bi santé sécurité travail | LA-108-C7637201B02F |
| Q1322 | BI | 28 | site:gov.bi plan continuité activité | – |
| Q1323 | KM | 1 | site:gouv.km prévention des violences sécurité | LA-174-C3DC7FFC5609 |
| Q1324 | KM | 3 | site:gouv.km conflits collectifs grèves travail | – |
| Q1325 | KM | 4 | site:gouv.km statistiques criminalité police | – |
| Q1326 | KM | 11 | site:gouv.km transport ferroviaire chemins de fer | – |
| Q1327 | KM | 13 | site:gouv.km surveillance pollution environnement | – |
| Q1328 | KM | 15 | site:gouv.km protection civile gestion catastrophes | – |
| Q1329 | KM | 19 | site:gouv.km permis construire réglementation bâtiment | – |
| Q1330 | KM | 20 | site:gouv.km autorisation manifestation sécurité événements | – |
| Q1331 | KM | 21 | site:gouv.km désinformation fausses nouvelles | – |
| Q1332 | KM | 22 | site:gouv.km éducation médias vérification information | – |
| Q1333 | KM | 26 | site:gouv.km assurance risques catastrophes | – |
| Q1334 | KM | 27 | site:gouv.km santé sécurité travail | – |
| Q1335 | KM | 28 | site:gouv.km plan continuité activité | – |
| Q1336 | KM | 29 | site:gouv.km retour expérience catastrophes inondations | – |
| Q1337 | KM | 30 | site:gouv.km stratégie intelligence artificielle | – |
| Q1338 | DJ | 1 | site:gouv.dj prévention des violences sécurité | – |
| Q1339 | DJ | 3 | site:gouv.dj conflits collectifs grèves travail | – |
| Q1340 | DJ | 4 | site:gouv.dj statistiques criminalité police | – |
| Q1341 | DJ | 5 | site:gouv.dj registre commerce sociétés | LA-262-BED4E8CED5CC |
| Q1342 | DJ | 7 | site:gouv.dj stabilité financière banques | – |
| Q1343 | DJ | 8 | site:gouv.dj affaires étrangères protocole diplomatique | – |
| Q1344 | DJ | 13 | site:gouv.dj surveillance pollution environnement | – |
| Q1345 | DJ | 18 | site:gouv.dj qualité eau potable | LA-262-AA735F422172 |
| Q1346 | DJ | 19 | site:gouv.dj permis construire réglementation bâtiment | LA-262-8CA2595F5BEB |
| Q1347 | DJ | 20 | site:gouv.dj autorisation manifestation sécurité événements | – |
| Q1348 | DJ | 21 | site:gouv.dj désinformation fausses nouvelles | – |
| Q1349 | DJ | 22 | site:gouv.dj éducation médias vérification information | – |
| Q1350 | DJ | 24 | site:gouv.dj recensement population | – |
| Q1351 | DJ | 26 | site:gouv.dj assurance risques catastrophes | – |
| Q1352 | DJ | 28 | site:gouv.dj plan continuité activité | – |
| Q1353 | TF | 1 | site:taaf.fr French Southern Territories prévention des violences sécurité | – |
| Q1354 | TF | 2 | site:taaf.fr French Southern Territories résultats élections | – |
| Q1355 | TF | 3 | site:taaf.fr French Southern Territories conflits collectifs grèves travail | – |
| Q1356 | TF | 4 | site:taaf.fr French Southern Territories statistiques criminalité police | – |
| Q1357 | TF | 5 | site:taaf.fr French Southern Territories registre commerce sociétés | – |
| Q1358 | TF | 6 | site:taaf.fr French Southern Territories jurisprudence décisions justice | – |
| Q1359 | TF | 7 | site:taaf.fr French Southern Territories stabilité financière banques | – |
| Q1360 | TF | 8 | site:taaf.fr French Southern Territories affaires étrangères protocole diplomatique | – |
| Q1361 | TF | 11 | site:taaf.fr French Southern Territories transport ferroviaire chemins de fer | – |
| Q1362 | TF | 12 | site:taaf.fr French Southern Territories résilience infrastructures | – |
| Q1363 | TF | 13 | site:taaf.fr French Southern Territories surveillance pollution environnement | – |
| Q1364 | TF | 14 | site:taaf.fr French Southern Territories surveillance santé publique | – |
| Q1365 | TF | 15 | site:taaf.fr French Southern Territories protection civile gestion catastrophes | LA-260-FB2B5178ABBC |
| Q1366 | TF | 16 | site:taaf.fr French Southern Territories régulation télécommunications | – |
| Q1367 | TF | 18 | site:taaf.fr French Southern Territories qualité eau potable | – |
| Q1368 | TF | 19 | site:taaf.fr French Southern Territories permis construire réglementation bâtiment | – |
| Q1369 | TF | 20 | site:taaf.fr French Southern Territories autorisation manifestation sécurité événements | – |
| Q1370 | TF | 21 | site:taaf.fr French Southern Territories désinformation fausses nouvelles | – |
| Q1371 | TF | 22 | site:taaf.fr French Southern Territories éducation médias vérification information | – |
| Q1372 | TF | 23 | site:taaf.fr French Southern Territories journal officiel lois | LA-260-895BCDE7A612 |
| Q1373 | TF | 26 | site:taaf.fr French Southern Territories assurance risques catastrophes | – |
| Q1374 | TF | 27 | site:taaf.fr French Southern Territories santé sécurité travail | – |
| Q1375 | TF | 28 | site:taaf.fr French Southern Territories plan continuité activité | – |
| Q1376 | TF | 29 | site:taaf.fr French Southern Territories retour expérience catastrophes inondations | – |
| Q1377 | TF | 30 | site:taaf.fr French Southern Territories stratégie intelligence artificielle | – |
| Q1378 | MG | 1 | site:gov.mg prévention des violences sécurité | – |
| Q1379 | MG | 4 | site:gov.mg statistiques criminalité police | – |
| Q1380 | MG | 5 | site:gov.mg registre commerce sociétés | – |
| Q1381 | MG | 6 | site:gov.mg jurisprudence décisions justice | LA-450-1D6F1467F766 |
| Q1382 | MG | 8 | site:gov.mg affaires étrangères protocole diplomatique | – |
| Q1383 | MG | 11 | site:gov.mg transport ferroviaire chemins de fer | – |
| Q1384 | MG | 13 | site:gov.mg surveillance pollution environnement | – |
| Q1385 | MG | 19 | site:gov.mg permis construire réglementation bâtiment | – |
| Q1386 | MG | 20 | site:gov.mg autorisation manifestation sécurité événements | – |
| Q1387 | MG | 21 | site:gov.mg désinformation fausses nouvelles | – |
| Q1388 | MG | 23 | site:gov.mg journal officiel lois | – |
| Q1389 | MG | 25 | site:gov.mg météorologie climat | – |
| Q1390 | MG | 26 | site:gov.mg assurance risques catastrophes | LA-450-AA579599CD08 |
| Q1391 | MG | 28 | site:gov.mg plan continuité activité | LA-450-8C37FA5220C7 |
| Q1392 | YT | 1 | site:mayotte.gouv.fr Mayotte prévention des violences sécurité | – |
| Q1393 | YT | 2 | site:mayotte.gouv.fr Mayotte résultats élections | LA-175-2C93DDEE183F LA-175-8D1F54DA954C LA-175-0E477914551E LA-175-319290E17754 LA-175-857CA2AA4ABB |
| Q1394 | YT | 3 | site:mayotte.gouv.fr Mayotte conflits collectifs grèves travail | – |
| Q1395 | YT | 4 | site:mayotte.gouv.fr Mayotte statistiques criminalité police | – |
| Q1396 | YT | 5 | site:mayotte.gouv.fr Mayotte registre commerce sociétés | – |
| Q1397 | YT | 6 | site:mayotte.gouv.fr Mayotte jurisprudence décisions justice | – |
| Q1398 | YT | 7 | site:mayotte.gouv.fr Mayotte stabilité financière banques | – |
| Q1399 | YT | 8 | site:mayotte.gouv.fr Mayotte affaires étrangères protocole diplomatique | – |
| Q1400 | YT | 11 | site:mayotte.gouv.fr Mayotte transport ferroviaire chemins de fer | – |
| Q1401 | YT | 12 | site:mayotte.gouv.fr Mayotte résilience infrastructures | – |
| Q1402 | YT | 13 | site:mayotte.gouv.fr Mayotte surveillance pollution environnement | LA-175-76574DC20B04 |
| Q1403 | YT | 14 | site:mayotte.gouv.fr Mayotte surveillance santé publique | – |
| Q1404 | YT | 15 | site:mayotte.gouv.fr Mayotte protection civile gestion catastrophes | – |
| Q1405 | YT | 16 | site:mayotte.gouv.fr Mayotte régulation télécommunications | – |
| Q1406 | YT | 17 | site:mayotte.gouv.fr Mayotte statistiques commerce douanes | – |
| Q1407 | YT | 19 | site:mayotte.gouv.fr Mayotte permis construire réglementation bâtiment | – |
| Q1408 | YT | 20 | site:mayotte.gouv.fr Mayotte autorisation manifestation sécurité événements | – |
| Q1409 | YT | 21 | site:mayotte.gouv.fr Mayotte désinformation fausses nouvelles | LA-175-32C04874C8D2 |
| Q1410 | YT | 22 | site:mayotte.gouv.fr Mayotte éducation médias vérification information | – |
| Q1411 | YT | 23 | site:mayotte.gouv.fr Mayotte journal officiel lois | – |
| Q1412 | YT | 24 | site:mayotte.gouv.fr Mayotte recensement population | – |
| Q1413 | YT | 25 | site:mayotte.gouv.fr Mayotte météorologie climat | LA-175-048D2D259C99 LA-175-AB0EEBC44053 LA-175-6075B420B917 |
| Q1414 | YT | 26 | site:mayotte.gouv.fr Mayotte assurance risques catastrophes | – |
| Q1415 | YT | 27 | site:mayotte.gouv.fr Mayotte santé sécurité travail | – |
| Q1416 | YT | 28 | site:mayotte.gouv.fr Mayotte plan continuité activité | – |
| Q1417 | YT | 29 | site:mayotte.gouv.fr Mayotte retour expérience catastrophes inondations | – |
| Q1418 | YT | 30 | site:mayotte.gouv.fr Mayotte stratégie intelligence artificielle | – |
| Q1419 | RE | 1 | site:reunion.gouv.fr Réunion prévention des violences sécurité | LA-638-621120EAE330 LA-638-4D7A6F32E8D6 LA-638-6B9CEF9F711A LA-638-7F2689A89565 LA-638-BBA18D19F86B LA-638-503C73503D6A |
| Q1420 | RE | 2 | site:reunion.gouv.fr Réunion résultats élections | LA-638-354C69E3FB6B LA-638-0DD5E14BB9A3 |
| Q1421 | RE | 3 | site:reunion.gouv.fr Réunion conflits collectifs grèves travail | – |
| Q1422 | RE | 4 | site:reunion.gouv.fr Réunion statistiques criminalité police | – |
| Q1423 | RE | 5 | site:reunion.gouv.fr Réunion registre commerce sociétés | – |
| Q1424 | RE | 6 | site:reunion.gouv.fr Réunion jurisprudence décisions justice | – |
| Q1425 | RE | 7 | site:reunion.gouv.fr Réunion stabilité financière banques | – |
| Q1426 | RE | 8 | site:reunion.gouv.fr Réunion affaires étrangères protocole diplomatique | – |
| Q1427 | RE | 11 | site:reunion.gouv.fr Réunion transport ferroviaire chemins de fer | – |
| Q1428 | RE | 12 | site:reunion.gouv.fr Réunion résilience infrastructures | – |
| Q1429 | RE | 13 | site:reunion.gouv.fr Réunion surveillance pollution environnement | LA-638-A1D884264CCE |
| Q1430 | RE | 14 | site:reunion.gouv.fr Réunion surveillance santé publique | – |
| Q1431 | RE | 15 | site:reunion.gouv.fr Réunion protection civile gestion catastrophes | LA-638-E7AE70746401 LA-638-BC0117086630 LA-638-246E161A13D7 LA-638-E92D63313283 |
| Q1432 | RE | 16 | site:reunion.gouv.fr Réunion régulation télécommunications | – |
| Q1433 | RE | 17 | site:reunion.gouv.fr Réunion statistiques commerce douanes | LA-638-5E2A1A6ACE87 |
| Q1434 | RE | 19 | site:reunion.gouv.fr Réunion permis construire réglementation bâtiment | LA-638-D09DA07AD8A0 |
| Q1435 | RE | 20 | site:reunion.gouv.fr Réunion autorisation manifestation sécurité événements | LA-638-73109BED4914 |
| Q1436 | RE | 21 | site:reunion.gouv.fr Réunion désinformation fausses nouvelles | – |
| Q1437 | RE | 22 | site:reunion.gouv.fr Réunion éducation médias vérification information | – |
| Q1438 | RE | 23 | site:reunion.gouv.fr Réunion journal officiel lois | – |
| Q1439 | RE | 25 | site:reunion.gouv.fr Réunion météorologie climat | – |
| Q1440 | RE | 26 | site:reunion.gouv.fr Réunion assurance risques catastrophes | – |
| Q1441 | RE | 28 | site:reunion.gouv.fr Réunion plan continuité activité | – |
| Q1442 | RE | 29 | site:reunion.gouv.fr Réunion retour expérience catastrophes inondations | – |
| Q1443 | RE | 30 | site:reunion.gouv.fr Réunion stratégie intelligence artificielle | LA-638-97397A615D93 |
| Q1444 | CM | 2 | site:gov.cm résultats élections | – |
| Q1445 | CM | 3 | site:gov.cm conflits collectifs grèves travail | – |
| Q1446 | CM | 6 | site:gov.cm jurisprudence décisions justice | LA-120-B362416DEEE2 |
| Q1447 | CM | 7 | site:gov.cm stabilité financière banques | – |
| Q1448 | CM | 8 | site:gov.cm affaires étrangères protocole diplomatique | – |
| Q1449 | CM | 10 | site:gov.cm autorité portuaire maritime | – |
| Q1450 | CM | 11 | site:gov.cm transport ferroviaire chemins de fer | – |
| Q1451 | CM | 12 | site:gov.cm résilience infrastructures | LA-120-593357F20D32 |
| Q1452 | CM | 13 | site:gov.cm surveillance pollution environnement | – |
| Q1453 | CM | 19 | site:gov.cm permis construire réglementation bâtiment | LA-120-C5FC1DA1863C LA-120-AA3D61F631B1 LA-120-2D9260550B5E |
| Q1454 | CM | 20 | site:gov.cm autorisation manifestation sécurité événements | – |
| Q1455 | CM | 22 | site:gov.cm éducation médias vérification information | LA-120-AE86F055D80C LA-120-77AB3B5F952D |
| Q1456 | CM | 23 | site:gov.cm journal officiel lois | – |
| Q1457 | CM | 26 | site:gov.cm assurance risques catastrophes | LA-120-3188A315D096 |
| Q1458 | CM | 27 | site:gov.cm santé sécurité travail | – |
| Q1459 | CM | 28 | site:gov.cm plan continuité activité | – |
| Q1460 | CM | 29 | site:gov.cm retour expérience catastrophes inondations | LA-120-3188A315D096 |
| Q1461 | CF | 3 | site:gouv.cf conflits collectifs grèves travail | – |
| Q1462 | CF | 4 | site:gouv.cf statistiques criminalité police | – |
| Q1463 | CF | 5 | site:gouv.cf registre commerce sociétés | LA-140-85F6ADAC61DA |
| Q1464 | CF | 6 | site:gouv.cf jurisprudence décisions justice | LA-140-D57CDED79224 |
| Q1465 | CF | 8 | site:gouv.cf affaires étrangères protocole diplomatique | LA-140-7EE7FDF2F7D0 |
| Q1466 | CF | 11 | site:gouv.cf transport ferroviaire chemins de fer | – |
| Q1467 | CF | 12 | site:gouv.cf résilience infrastructures | – |
| Q1468 | CF | 13 | site:gouv.cf surveillance pollution environnement | – |
| Q1469 | CF | 15 | site:gouv.cf protection civile gestion catastrophes | – |
| Q1470 | CF | 19 | site:gouv.cf permis construire réglementation bâtiment | LA-140-AB2C8ABE2BC1 |
| Q1471 | CF | 20 | site:gouv.cf autorisation manifestation sécurité événements | – |
| Q1472 | CF | 21 | site:gouv.cf désinformation fausses nouvelles | – |
| Q1473 | CF | 22 | site:gouv.cf éducation médias vérification information | – |
| Q1474 | CF | 23 | site:gouv.cf journal officiel lois | LA-140-ACFBF4C290DF |
| Q1475 | CF | 25 | site:gouv.cf météorologie climat | – |
| Q1476 | CF | 26 | site:gouv.cf assurance risques catastrophes | – |
| Q1477 | CF | 27 | site:gouv.cf santé sécurité travail | LA-140-CE82586BFAAA |
| Q1478 | CF | 28 | site:gouv.cf plan continuité activité | – |
| Q1479 | CF | 29 | site:gouv.cf retour expérience catastrophes inondations | – |
| Q1480 | TD | 3 | site:gouv.td conflits collectifs grèves travail | – |
| Q1481 | TD | 4 | site:gouv.td statistiques criminalité police | – |
| Q1482 | TD | 5 | site:gouv.td registre commerce sociétés | LA-148-CB7027879DEA LA-148-698FAD3868D3 |
| Q1483 | TD | 8 | site:gouv.td affaires étrangères protocole diplomatique | – |
| Q1484 | TD | 11 | site:gouv.td transport ferroviaire chemins de fer | – |
| Q1485 | TD | 13 | site:gouv.td surveillance pollution environnement | – |
| Q1486 | TD | 19 | site:gouv.td permis construire réglementation bâtiment | – |
| Q1487 | TD | 20 | site:gouv.td autorisation manifestation sécurité événements | – |
| Q1488 | TD | 21 | site:gouv.td désinformation fausses nouvelles | – |
| Q1489 | TD | 22 | site:gouv.td éducation médias vérification information | – |
| Q1490 | TD | 23 | site:gouv.td journal officiel lois | LA-148-682A44AF1DDD |
| Q1491 | TD | 27 | site:gouv.td santé sécurité travail | – |
| Q1492 | TD | 28 | site:gouv.td plan continuité activité | – |
| Q1493 | TD | 29 | site:gouv.td retour expérience catastrophes inondations | – |
| Q1494 | CG | 1 | site:gouv.cg prévention des violences sécurité | – |
| Q1495 | CG | 3 | site:gouv.cg conflits collectifs grèves travail | – |
| Q1496 | CG | 4 | site:gouv.cg statistiques criminalité police | – |
| Q1497 | CG | 5 | site:gouv.cg registre commerce sociétés | LA-178-E914525864DE |
| Q1498 | CG | 6 | site:gouv.cg jurisprudence décisions justice | – |
| Q1499 | CG | 8 | site:gouv.cg affaires étrangères protocole diplomatique | – |
| Q1500 | CG | 12 | site:gouv.cg résilience infrastructures | – |
| Q1501 | CG | 13 | site:gouv.cg surveillance pollution environnement | LA-178-2F6393015692 |
| Q1502 | CG | 15 | site:gouv.cg protection civile gestion catastrophes | LA-178-71550DD400A1 |
| Q1503 | CG | 16 | site:gouv.cg régulation télécommunications | LA-178-7523C4814212 LA-178-345F8F547B35 |
| Q1504 | CG | 19 | site:gouv.cg permis construire réglementation bâtiment | LA-178-345F8F547B35 |
| Q1505 | CG | 20 | site:gouv.cg autorisation manifestation sécurité événements | – |
| Q1506 | CG | 21 | site:gouv.cg désinformation fausses nouvelles | – |
| Q1507 | CG | 22 | site:gouv.cg éducation médias vérification information | – |
| Q1508 | CG | 23 | site:gouv.cg journal officiel lois | LA-178-A2F9A09049A8 LA-178-D9941C6979D2 LA-178-C4D3DDA8ACA8 |
| Q1509 | CG | 24 | site:gouv.cg recensement population | – |
| Q1510 | CG | 25 | site:gouv.cg météorologie climat | LA-178-7D1E51BEA525 |
| Q1511 | CG | 26 | site:gouv.cg assurance risques catastrophes | – |
| Q1512 | CG | 28 | site:gouv.cg plan continuité activité | – |
| Q1513 | CG | 29 | site:gouv.cg retour expérience catastrophes inondations | – |
| Q1514 | CD | 3 | site:gouv.cd conflits collectifs grèves travail | – |
| Q1515 | CD | 4 | site:gouv.cd statistiques criminalité police | – |
| Q1516 | CD | 5 | site:gouv.cd registre commerce sociétés | – |
| Q1517 | CD | 8 | site:gouv.cd affaires étrangères protocole diplomatique | – |
| Q1518 | CD | 10 | site:gouv.cd autorité portuaire maritime | – |
| Q1519 | CD | 11 | site:gouv.cd transport ferroviaire chemins de fer | LA-180-6F13D626B790 |
| Q1520 | CD | 12 | site:gouv.cd résilience infrastructures | – |
| Q1521 | CD | 13 | site:gouv.cd surveillance pollution environnement | – |
| Q1522 | CD | 19 | site:gouv.cd permis construire réglementation bâtiment | LA-180-B851DE47C1C6 LA-180-E0D575AA8C07 |
| Q1523 | CD | 20 | site:gouv.cd autorisation manifestation sécurité événements | – |
| Q1524 | CD | 21 | site:gouv.cd désinformation fausses nouvelles | LA-180-C65D9E564374 |
| Q1525 | CD | 22 | site:gouv.cd éducation médias vérification information | LA-180-C65D9E564374 |
| Q1526 | CD | 23 | site:gouv.cd journal officiel lois | LA-180-D120DC74E398 LA-180-25398C74B9D5 LA-180-C531362010C3 |
| Q1527 | CD | 25 | site:gouv.cd météorologie climat | – |
| Q1528 | CD | 26 | site:gouv.cd assurance risques catastrophes | – |
| Q1529 | CD | 27 | site:gouv.cd santé sécurité travail | LA-180-433722DFFAEB |
| Q1530 | CD | 28 | site:gouv.cd plan continuité activité | – |
| Q1531 | CD | 30 | site:gouv.cd stratégie intelligence artificielle | LA-180-245E8FF88DB6 |
| Q1532 | GA | 4 | site:gouv.ga statistiques criminalité police | – |
| Q1533 | GA | 5 | site:gouv.ga registre commerce sociétés | – |
| Q1534 | GA | 6 | site:gouv.ga jurisprudence décisions justice | – |
| Q1535 | GA | 7 | site:gouv.ga stabilité financière banques | – |
| Q1536 | GA | 8 | site:gouv.ga affaires étrangères protocole diplomatique | – |
| Q1537 | GA | 11 | site:gouv.ga transport ferroviaire chemins de fer | LA-266-255C3B4B7D5D |
| Q1538 | GA | 12 | site:gouv.ga résilience infrastructures | LA-266-31C351535640 LA-266-89EEF28E365F |
| Q1539 | GA | 13 | site:gouv.ga surveillance pollution environnement | – |
| Q1540 | GA | 15 | site:gouv.ga protection civile gestion catastrophes | – |
| Q1541 | GA | 16 | site:gouv.ga régulation télécommunications | – |
| Q1542 | GA | 19 | site:gouv.ga permis construire réglementation bâtiment | – |
| Q1543 | GA | 20 | site:gouv.ga autorisation manifestation sécurité événements | – |
| Q1544 | GA | 21 | site:gouv.ga désinformation fausses nouvelles | – |
| Q1545 | GA | 22 | site:gouv.ga éducation médias vérification information | LA-266-E4B5C73E8ADF |
| Q1546 | GA | 23 | site:gouv.ga journal officiel lois | LA-266-C164858DB38F |
| Q1547 | GA | 26 | site:gouv.ga assurance risques catastrophes | – |
| Q1548 | GA | 27 | site:gouv.ga santé sécurité travail | LA-266-C76AC6B1636A LA-266-6E5865E66C49 LA-266-55D61C2C0A54 LA-266-BA1E6B0DAE4C |
| Q1549 | GA | 28 | site:gouv.ga plan continuité activité | LA-266-2B62031CAC54 |
| Q1550 | GA | 29 | site:gouv.ga retour expérience catastrophes inondations | – |
| Q1551 | BJ | 1 | site:gouv.bj prévention des violences sécurité | LA-204-B70EE572095E LA-204-81F851191C77 |
| Q1552 | BJ | 4 | site:gouv.bj statistiques criminalité police | – |
| Q1553 | BJ | 5 | site:gouv.bj registre commerce sociétés | – |
| Q1554 | BJ | 7 | site:gouv.bj stabilité financière banques | – |
| Q1555 | BJ | 8 | site:gouv.bj affaires étrangères protocole diplomatique | LA-204-C3A01DB8A309 |
| Q1556 | BJ | 11 | site:gouv.bj transport ferroviaire chemins de fer | – |
| Q1557 | BJ | 15 | site:gouv.bj protection civile gestion catastrophes | LA-204-012F235A30F9 LA-204-978D9412958D LA-204-40B2973819C4 |
| Q1558 | BJ | 16 | site:gouv.bj régulation télécommunications | LA-204-6D107343E764 |
| Q1559 | BJ | 19 | site:gouv.bj permis construire réglementation bâtiment | LA-204-57AA16E549C0 LA-204-C0842F7E6155 LA-204-1EA00BEC15C9 LA-204-E0106D197449 |
| Q1560 | BJ | 20 | site:gouv.bj autorisation manifestation sécurité événements | – |
| Q1561 | BJ | 21 | site:gouv.bj désinformation fausses nouvelles | – |
| Q1562 | BJ | 22 | site:gouv.bj éducation médias vérification information | – |
| Q1563 | BJ | 26 | site:gouv.bj assurance risques catastrophes | – |
| Q1564 | BJ | 28 | site:gouv.bj plan continuité activité | – |
| Q1565 | BJ | 29 | site:gouv.bj retour expérience catastrophes inondations | – |
| Q1566 | BF | 1 | site:gov.bf prévention des violences sécurité | – |
| Q1567 | BF | 3 | site:gov.bf conflits collectifs grèves travail | LA-854-A6D4F77FB380 LA-854-2E310F28255D |
| Q1568 | BF | 4 | site:gov.bf statistiques criminalité police | – |
| Q1569 | BF | 5 | site:gov.bf registre commerce sociétés | – |
| Q1570 | BF | 7 | site:gov.bf stabilité financière banques | – |
| Q1571 | BF | 8 | site:gov.bf affaires étrangères protocole diplomatique | – |
| Q1572 | BF | 10 | site:gov.bf autorité portuaire maritime | – |
| Q1573 | BF | 11 | site:gov.bf transport ferroviaire chemins de fer | – |
| Q1574 | BF | 13 | site:gov.bf surveillance pollution environnement | – |
| Q1575 | BF | 16 | site:gov.bf régulation télécommunications | – |
| Q1576 | BF | 19 | site:gov.bf permis construire réglementation bâtiment | LA-854-8340B58AFE1A |
| Q1577 | BF | 20 | site:gov.bf autorisation manifestation sécurité événements | – |
| Q1578 | BF | 22 | site:gov.bf éducation médias vérification information | – |
| Q1579 | BF | 26 | site:gov.bf assurance risques catastrophes | – |
| Q1580 | BF | 27 | site:gov.bf santé sécurité travail | LA-854-7D70C06D498A LA-854-059D567A5DF6 LA-854-31D3839AF2F6 |
| Q1581 | BF | 28 | site:gov.bf plan continuité activité | LA-854-F847AF8795C4 |
| Q1582 | BF | 29 | site:gov.bf retour expérience catastrophes inondations | LA-854-C5785EED06CB |
| Q1583 | BF | 30 | site:gov.bf stratégie intelligence artificielle | LA-854-915DCE36E41C LA-854-11C482CC3C54 LA-854-2AC38D956B1D |
| Q1584 | CI | 1 | site:gouv.ci prévention des violences sécurité | LA-384-BCBDC96DAE2F |
| Q1585 | CI | 3 | site:gouv.ci conflits collectifs grèves travail | – |
| Q1586 | CI | 4 | site:gouv.ci statistiques criminalité police | – |
| Q1587 | CI | 5 | site:gouv.ci registre commerce sociétés | LA-384-BCBDC96DAE2F |
| Q1588 | CI | 6 | site:gouv.ci jurisprudence décisions justice | – |
| Q1589 | CI | 7 | site:gouv.ci stabilité financière banques | – |
| Q1590 | CI | 8 | site:gouv.ci affaires étrangères protocole diplomatique | – |
| Q1591 | CI | 12 | site:gouv.ci résilience infrastructures | LA-384-A72E509C74EF |
| Q1592 | CI | 13 | site:gouv.ci surveillance pollution environnement | – |
| Q1593 | CI | 15 | site:gouv.ci protection civile gestion catastrophes | LA-384-C3751B65E3CC |
| Q1594 | CI | 16 | site:gouv.ci régulation télécommunications | LA-384-137E15FE1B13 LA-384-1E1BA484D220 LA-384-D45C11B7A1D5 |
| Q1595 | CI | 19 | site:gouv.ci permis construire réglementation bâtiment | LA-384-137E15FE1B13 |
| Q1596 | CI | 20 | site:gouv.ci autorisation manifestation sécurité événements | – |
| Q1597 | CI | 21 | site:gouv.ci désinformation fausses nouvelles | LA-384-832B4AFDB2BB LA-384-CEE0AB603568 |
| Q1598 | CI | 22 | site:gouv.ci éducation médias vérification information | – |
| Q1599 | CI | 26 | site:gouv.ci assurance risques catastrophes | – |
| Q1600 | CI | 27 | site:gouv.ci santé sécurité travail | LA-384-4429FF7DD5B9 LA-384-802FBE4E3CB9 |
| Q1601 | CI | 28 | site:gouv.ci plan continuité activité | – |
| Q1602 | CI | 29 | site:gouv.ci retour expérience catastrophes inondations | – |
| Q1603 | GN | 1 | site:gov.gn prévention des violences sécurité | – |
| Q1604 | GN | 4 | site:gov.gn statistiques criminalité police | – |
| Q1605 | GN | 5 | site:gov.gn registre commerce sociétés | – |
| Q1606 | GN | 6 | site:gov.gn jurisprudence décisions justice | – |
| Q1607 | GN | 8 | site:gov.gn affaires étrangères protocole diplomatique | – |
| Q1608 | GN | 11 | site:gov.gn transport ferroviaire chemins de fer | – |
| Q1609 | GN | 12 | site:gov.gn résilience infrastructures | LA-324-C4F812429D9F |
| Q1610 | GN | 13 | site:gov.gn surveillance pollution environnement | LA-324-C4F812429D9F |
| Q1611 | GN | 15 | site:gov.gn protection civile gestion catastrophes | LA-324-4B26BDE8E43E LA-324-3E854E5080F2 |
| Q1612 | GN | 16 | site:gov.gn régulation télécommunications | LA-324-CBDF3581B57F LA-324-FE52F7184138 LA-324-B8A375C66F8A LA-324-E8154A1CA041 |
| Q1613 | GN | 20 | site:gov.gn autorisation manifestation sécurité événements | – |
| Q1614 | GN | 21 | site:gov.gn désinformation fausses nouvelles | – |
| Q1615 | GN | 22 | site:gov.gn éducation médias vérification information | – |
| Q1616 | GN | 26 | site:gov.gn assurance risques catastrophes | – |
| Q1617 | GN | 28 | site:gov.gn plan continuité activité | – |
| Q1618 | GN | 29 | site:gov.gn retour expérience catastrophes inondations | – |
| Q1619 | ML | 3 | site:gouv.ml conflits collectifs grèves travail | – |
| Q1620 | ML | 5 | site:gouv.ml registre commerce sociétés | – |
| Q1621 | ML | 6 | site:gouv.ml jurisprudence décisions justice | – |
| Q1622 | ML | 7 | site:gouv.ml stabilité financière banques | LA-466-03639537B434 LA-466-CE4017726B6F |
| Q1623 | ML | 8 | site:gouv.ml affaires étrangères protocole diplomatique | – |
| Q1624 | ML | 10 | site:gouv.ml autorité portuaire maritime | – |
| Q1625 | ML | 11 | site:gouv.ml transport ferroviaire chemins de fer | – |
| Q1626 | ML | 13 | site:gouv.ml surveillance pollution environnement | – |
| Q1627 | ML | 19 | site:gouv.ml permis construire réglementation bâtiment | LA-466-32B88A354B64 LA-466-0E3E1D5EB41B |
| Q1628 | ML | 20 | site:gouv.ml autorisation manifestation sécurité événements | – |
| Q1629 | ML | 21 | site:gouv.ml désinformation fausses nouvelles | – |
| Q1630 | ML | 22 | site:gouv.ml éducation médias vérification information | – |
| Q1631 | ML | 23 | site:gouv.ml journal officiel lois | LA-466-E611A490F10E |
| Q1632 | ML | 25 | site:gouv.ml météorologie climat | – |
| Q1633 | ML | 26 | site:gouv.ml assurance risques catastrophes | – |
| Q1634 | ML | 28 | site:gouv.ml plan continuité activité | – |
| Q1635 | ML | 30 | site:gouv.ml stratégie intelligence artificielle | – |
| Q1636 | NE | 1 | site:gouv.ne prévention des violences sécurité | LA-562-7789B00F4D04 |
| Q1637 | NE | 3 | site:gouv.ne conflits collectifs grèves travail | – |
| Q1638 | NE | 5 | site:gouv.ne registre commerce sociétés | – |
| Q1639 | NE | 6 | site:gouv.ne jurisprudence décisions justice | – |
| Q1640 | NE | 7 | site:gouv.ne stabilité financière banques | – |
| Q1641 | NE | 8 | site:gouv.ne affaires étrangères protocole diplomatique | LA-562-5F5C231BDAF6 |
| Q1642 | NE | 11 | site:gouv.ne transport ferroviaire chemins de fer | – |
| Q1643 | NE | 12 | site:gouv.ne résilience infrastructures | – |
| Q1644 | NE | 13 | site:gouv.ne surveillance pollution environnement | – |
| Q1645 | NE | 15 | site:gouv.ne protection civile gestion catastrophes | – |
| Q1646 | NE | 19 | site:gouv.ne permis construire réglementation bâtiment | LA-562-358B3BDDDEE4 |
| Q1647 | NE | 20 | site:gouv.ne autorisation manifestation sécurité événements | – |
| Q1648 | NE | 21 | site:gouv.ne désinformation fausses nouvelles | LA-562-8768DB2CA828 LA-562-113958185063 |
| Q1649 | NE | 22 | site:gouv.ne éducation médias vérification information | – |
| Q1650 | NE | 27 | site:gouv.ne santé sécurité travail | LA-562-7A73D0DD8EAB LA-562-99F7A6109C87 |
| Q1651 | NE | 28 | site:gouv.ne plan continuité activité | – |
| Q1652 | NE | 29 | site:gouv.ne retour expérience catastrophes inondations | – |
| Q1653 | NE | 30 | site:gouv.ne stratégie intelligence artificielle | LA-562-3631234E6DBC |
| Q1654 | SN | 1 | site:gouv.sn prévention des violences sécurité | LA-686-D562645D474D |
| Q1655 | SN | 4 | site:gouv.sn statistiques criminalité police | – |
| Q1656 | SN | 5 | site:gouv.sn registre commerce sociétés | – |
| Q1657 | SN | 6 | site:gouv.sn jurisprudence décisions justice | LA-686-E7D52A48A607 |
| Q1658 | SN | 7 | site:gouv.sn stabilité financière banques | – |
| Q1659 | SN | 8 | site:gouv.sn affaires étrangères protocole diplomatique | – |
| Q1660 | SN | 11 | site:gouv.sn transport ferroviaire chemins de fer | – |
| Q1661 | SN | 12 | site:gouv.sn résilience infrastructures | LA-686-4468BA2BDEF1 |
| Q1662 | SN | 19 | site:gouv.sn permis construire réglementation bâtiment | – |
| Q1663 | SN | 20 | site:gouv.sn autorisation manifestation sécurité événements | – |
| Q1664 | SN | 21 | site:gouv.sn désinformation fausses nouvelles | – |
| Q1665 | SN | 22 | site:gouv.sn éducation médias vérification information | – |
| Q1666 | SN | 24 | site:gouv.sn recensement population | – |
| Q1667 | SN | 25 | site:gouv.sn météorologie climat | – |
| Q1668 | SN | 26 | site:gouv.sn assurance risques catastrophes | LA-686-A7A624D1B27C |
| Q1669 | SN | 27 | site:gouv.sn santé sécurité travail | LA-686-265FAADAFBAE LA-686-273E2DE761B9 LA-686-1275B1480DCC LA-686-1B46BC997E5A LA-686-D8F76C7D3DB1 |
| Q1670 | SN | 28 | site:gouv.sn plan continuité activité | – |
| Q1671 | SN | 29 | site:gouv.sn retour expérience catastrophes inondations | – |
| Q1672 | TG | 1 | site:gouv.tg prévention des violences sécurité | – |
| Q1673 | TG | 3 | site:gouv.tg conflits collectifs grèves travail | – |
| Q1674 | TG | 4 | site:gouv.tg statistiques criminalité police | – |
| Q1675 | TG | 5 | site:gouv.tg registre commerce sociétés | – |
| Q1676 | TG | 6 | site:gouv.tg jurisprudence décisions justice | – |
| Q1677 | TG | 8 | site:gouv.tg affaires étrangères protocole diplomatique | LA-768-514494933377 |
| Q1678 | TG | 12 | site:gouv.tg résilience infrastructures | – |
| Q1679 | TG | 15 | site:gouv.tg protection civile gestion catastrophes | LA-768-1E7FECEF8ED7 LA-768-565C55220D2C |
| Q1680 | TG | 19 | site:gouv.tg permis construire réglementation bâtiment | LA-768-B07F273C83E7 LA-768-E7975826156F LA-768-0E4189200E6A LA-768-66C7FE55399C LA-768-193377197D83 |
| Q1681 | TG | 20 | site:gouv.tg autorisation manifestation sécurité événements | – |
| Q1682 | TG | 21 | site:gouv.tg désinformation fausses nouvelles | – |
| Q1683 | TG | 22 | site:gouv.tg éducation médias vérification information | – |
| Q1684 | TG | 26 | site:gouv.tg assurance risques catastrophes | – |
| Q1685 | TG | 28 | site:gouv.tg plan continuité activité | – |
| Q1686 | TG | 29 | site:gouv.tg retour expérience catastrophes inondations | – |
| Q1687 | GP | 1 | site:guadeloupe.gouv.fr Guadeloupe prévention des violences sécurité | – |
| Q1688 | GP | 2 | site:guadeloupe.gouv.fr Guadeloupe résultats élections | LA-312-50D6B8EA86D9 LA-312-AFF0F59CD653 LA-312-ECBE88BC5EFE |
| Q1689 | GP | 4 | site:guadeloupe.gouv.fr Guadeloupe statistiques criminalité police | – |
| Q1690 | GP | 5 | site:guadeloupe.gouv.fr Guadeloupe registre commerce sociétés | LA-312-B7D49E914FE2 LA-312-C009E3380CBE LA-312-ABAF7F0205B6 |
| Q1691 | GP | 6 | site:guadeloupe.gouv.fr Guadeloupe jurisprudence décisions justice | – |
| Q1692 | GP | 7 | site:guadeloupe.gouv.fr Guadeloupe stabilité financière banques | – |
| Q1693 | GP | 8 | site:guadeloupe.gouv.fr Guadeloupe affaires étrangères protocole diplomatique | – |
| Q1694 | GP | 11 | site:guadeloupe.gouv.fr Guadeloupe transport ferroviaire chemins de fer | – |
| Q1695 | GP | 12 | site:guadeloupe.gouv.fr Guadeloupe résilience infrastructures | – |
| Q1696 | GP | 13 | site:guadeloupe.gouv.fr Guadeloupe surveillance pollution environnement | LA-312-341ED78842FD |
| Q1697 | GP | 14 | site:guadeloupe.gouv.fr Guadeloupe surveillance santé publique | LA-312-65C0EA4CE0B4 |
| Q1698 | GP | 15 | site:guadeloupe.gouv.fr Guadeloupe protection civile gestion catastrophes | LA-312-4489AA5FB332 LA-312-CAB7FAA91C00 LA-312-D7193E850533 LA-312-1A27D17EE031 |
| Q1699 | GP | 16 | site:guadeloupe.gouv.fr Guadeloupe régulation télécommunications | – |
| Q1700 | GP | 18 | site:guadeloupe.gouv.fr Guadeloupe qualité eau potable | – |
| Q1701 | GP | 19 | site:guadeloupe.gouv.fr Guadeloupe permis construire réglementation bâtiment | – |
| Q1702 | GP | 20 | site:guadeloupe.gouv.fr Guadeloupe autorisation manifestation sécurité événements | LA-312-06A4993B45F1 LA-312-0B269982A2D3 |
| Q1703 | GP | 21 | site:guadeloupe.gouv.fr Guadeloupe désinformation fausses nouvelles | LA-312-065B76CE69F0 |
| Q1704 | GP | 22 | site:guadeloupe.gouv.fr Guadeloupe éducation médias vérification information | – |
| Q1705 | GP | 23 | site:guadeloupe.gouv.fr Guadeloupe journal officiel lois | – |
| Q1706 | GP | 25 | site:guadeloupe.gouv.fr Guadeloupe météorologie climat | – |
| Q1707 | GP | 26 | site:guadeloupe.gouv.fr Guadeloupe assurance risques catastrophes | – |
| Q1708 | GP | 27 | site:guadeloupe.gouv.fr Guadeloupe santé sécurité travail | – |
| Q1709 | GP | 28 | site:guadeloupe.gouv.fr Guadeloupe plan continuité activité | – |
| Q1710 | GP | 29 | site:guadeloupe.gouv.fr Guadeloupe retour expérience catastrophes inondations | – |
| Q1711 | GP | 30 | site:guadeloupe.gouv.fr Guadeloupe stratégie intelligence artificielle | – |
| Q1712 | HT | 1 | site:gouv.ht prévention des violences sécurité | – |
| Q1713 | HT | 2 | site:gouv.ht résultats élections | – |
| Q1714 | HT | 4 | site:gouv.ht statistiques criminalité police | – |
| Q1715 | HT | 5 | site:gouv.ht registre commerce sociétés | LA-332-897F15F992D3 LA-332-88F97173905B |
| Q1716 | HT | 6 | site:gouv.ht jurisprudence décisions justice | – |
| Q1717 | HT | 8 | site:gouv.ht affaires étrangères protocole diplomatique | – |
| Q1718 | HT | 11 | site:gouv.ht transport ferroviaire chemins de fer | – |
| Q1719 | HT | 13 | site:gouv.ht surveillance pollution environnement | LA-332-743644AFFFE2 |
| Q1720 | HT | 20 | site:gouv.ht autorisation manifestation sécurité événements | – |
| Q1721 | HT | 21 | site:gouv.ht désinformation fausses nouvelles | – |
| Q1722 | HT | 22 | site:gouv.ht éducation médias vérification information | – |
| Q1723 | HT | 26 | site:gouv.ht assurance risques catastrophes | – |
| Q1724 | HT | 27 | site:gouv.ht santé sécurité travail | – |
| Q1725 | HT | 28 | site:gouv.ht plan continuité activité | – |
| Q1726 | HT | 29 | site:gouv.ht retour expérience catastrophes inondations | – |
| Q1727 | MQ | 1 | site:martinique.gouv.fr Martinique prévention des violences sécurité | LA-474-E7524940517D |
| Q1728 | MQ | 2 | site:martinique.gouv.fr Martinique résultats élections | LA-474-1495EE31A319 LA-474-DCAE5076EB36 |
| Q1729 | MQ | 3 | site:martinique.gouv.fr Martinique conflits collectifs grèves travail | – |
| Q1730 | MQ | 4 | site:martinique.gouv.fr Martinique statistiques criminalité police | – |
| Q1731 | MQ | 5 | site:martinique.gouv.fr Martinique registre commerce sociétés | – |
| Q1732 | MQ | 6 | site:martinique.gouv.fr Martinique jurisprudence décisions justice | – |
| Q1733 | MQ | 7 | site:martinique.gouv.fr Martinique stabilité financière banques | – |
| Q1734 | MQ | 8 | site:martinique.gouv.fr Martinique affaires étrangères protocole diplomatique | – |
| Q1735 | MQ | 11 | site:martinique.gouv.fr Martinique transport ferroviaire chemins de fer | – |
| Q1736 | MQ | 12 | site:martinique.gouv.fr Martinique résilience infrastructures | – |
| Q1737 | MQ | 13 | site:martinique.gouv.fr Martinique surveillance pollution environnement | LA-474-F3CCD291F4DE LA-474-3FB8B47E8B33 |
| Q1738 | MQ | 14 | site:martinique.gouv.fr Martinique surveillance santé publique | LA-474-DF3DA1FFEB56 LA-474-5D56AAD0BD2C LA-474-24AC21DA396A LA-474-F3CCD291F4DE |
| Q1739 | MQ | 15 | site:martinique.gouv.fr Martinique protection civile gestion catastrophes | – |
| Q1740 | MQ | 16 | site:martinique.gouv.fr Martinique régulation télécommunications | – |
| Q1741 | MQ | 17 | site:martinique.gouv.fr Martinique statistiques commerce douanes | – |
| Q1742 | MQ | 18 | site:martinique.gouv.fr Martinique qualité eau potable | – |
| Q1743 | MQ | 19 | site:martinique.gouv.fr Martinique permis construire réglementation bâtiment | – |
| Q1744 | MQ | 20 | site:martinique.gouv.fr Martinique autorisation manifestation sécurité événements | – |
| Q1745 | MQ | 21 | site:martinique.gouv.fr Martinique désinformation fausses nouvelles | – |
| Q1746 | MQ | 22 | site:martinique.gouv.fr Martinique éducation médias vérification information | – |
| Q1747 | MQ | 23 | site:martinique.gouv.fr Martinique journal officiel lois | – |
| Q1748 | MQ | 26 | site:martinique.gouv.fr Martinique assurance risques catastrophes | – |
| Q1749 | MQ | 27 | site:martinique.gouv.fr Martinique santé sécurité travail | – |
| Q1750 | MQ | 28 | site:martinique.gouv.fr Martinique plan continuité activité | – |
| Q1751 | MQ | 29 | site:martinique.gouv.fr Martinique retour expérience catastrophes inondations | – |
| Q1752 | MQ | 30 | site:martinique.gouv.fr Martinique stratégie intelligence artificielle | – |
| Q1753 | BL | 1 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy prévention des violences sécurité | – |
| Q1754 | BL | 2 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy résultats élections | LA-652-D8A500882C16 LA-652-CB0816A2B43B |
| Q1755 | BL | 3 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy conflits collectifs grèves travail | – |
| Q1756 | BL | 4 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy statistiques criminalité police | – |
| Q1757 | BL | 5 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy registre commerce sociétés | – |
| Q1758 | BL | 6 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy jurisprudence décisions justice | – |
| Q1759 | BL | 7 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy stabilité financière banques | – |
| Q1760 | BL | 8 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy affaires étrangères protocole diplomatique | – |
| Q1761 | BL | 11 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy transport ferroviaire chemins de fer | – |
| Q1762 | BL | 12 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy résilience infrastructures | – |
| Q1763 | BL | 13 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy surveillance pollution environnement | – |
| Q1764 | BL | 14 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy surveillance santé publique | – |
| Q1765 | BL | 15 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy protection civile gestion catastrophes | LA-652-4C51C1263E9A |
| Q1766 | BL | 16 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy régulation télécommunications | – |
| Q1767 | BL | 17 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy statistiques commerce douanes | – |
| Q1768 | BL | 18 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy qualité eau potable | – |
| Q1769 | BL | 19 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy permis construire réglementation bâtiment | – |
| Q1770 | BL | 20 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy autorisation manifestation sécurité événements | – |
| Q1771 | BL | 21 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy désinformation fausses nouvelles | – |
| Q1772 | BL | 22 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy éducation médias vérification information | – |
| Q1773 | BL | 23 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy journal officiel lois | – |
| Q1774 | BL | 24 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy recensement population | – |
| Q1775 | BL | 25 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy météorologie climat | – |
| Q1776 | BL | 26 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy assurance risques catastrophes | – |
| Q1777 | BL | 27 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy santé sécurité travail | – |
| Q1778 | BL | 28 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy plan continuité activité | – |
| Q1779 | BL | 29 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy retour expérience catastrophes inondations | – |
| Q1780 | BL | 30 | site:saint-barth-saint-martin.gouv.fr Saint Barthélemy stratégie intelligence artificielle | – |
| Q1781 | MF | 1 | site:saint-barth-saint-martin.gouv.fr Saint Martin prévention des violences sécurité | – |
| Q1782 | MF | 2 | site:saint-barth-saint-martin.gouv.fr Saint Martin résultats élections | LA-663-4CBF27BA248D LA-652-D8A500882C16 LA-652-CB0816A2B43B |
| Q1783 | MF | 3 | site:saint-barth-saint-martin.gouv.fr Saint Martin conflits collectifs grèves travail | – |
| Q1784 | MF | 4 | site:saint-barth-saint-martin.gouv.fr Saint Martin statistiques criminalité police | – |
| Q1785 | MF | 5 | site:saint-barth-saint-martin.gouv.fr Saint Martin registre commerce sociétés | – |
| Q1786 | MF | 6 | site:saint-barth-saint-martin.gouv.fr Saint Martin jurisprudence décisions justice | – |
| Q1787 | MF | 7 | site:saint-barth-saint-martin.gouv.fr Saint Martin stabilité financière banques | – |
| Q1788 | MF | 8 | site:saint-barth-saint-martin.gouv.fr Saint Martin affaires étrangères protocole diplomatique | – |
| Q1789 | MF | 11 | site:saint-barth-saint-martin.gouv.fr Saint Martin transport ferroviaire chemins de fer | – |
| Q1790 | MF | 13 | site:saint-barth-saint-martin.gouv.fr Saint Martin surveillance pollution environnement | LA-663-7C03645488D9 |
| Q1791 | MF | 14 | site:saint-barth-saint-martin.gouv.fr Saint Martin surveillance santé publique | – |
| Q1792 | MF | 15 | site:saint-barth-saint-martin.gouv.fr Saint Martin protection civile gestion catastrophes | LA-652-4C51C1263E9A |
| Q1793 | MF | 16 | site:saint-barth-saint-martin.gouv.fr Saint Martin régulation télécommunications | – |
| Q1794 | MF | 17 | site:saint-barth-saint-martin.gouv.fr Saint Martin statistiques commerce douanes | – |
| Q1795 | MF | 18 | site:saint-barth-saint-martin.gouv.fr Saint Martin qualité eau potable | – |
| Q1796 | MF | 19 | site:saint-barth-saint-martin.gouv.fr Saint Martin permis construire réglementation bâtiment | – |
| Q1797 | MF | 20 | site:saint-barth-saint-martin.gouv.fr Saint Martin autorisation manifestation sécurité événements | – |
| Q1798 | MF | 21 | site:saint-barth-saint-martin.gouv.fr Saint Martin désinformation fausses nouvelles | – |
| Q1799 | MF | 22 | site:saint-barth-saint-martin.gouv.fr Saint Martin éducation médias vérification information | – |
| Q1800 | MF | 23 | site:saint-barth-saint-martin.gouv.fr Saint Martin journal officiel lois | – |
| Q1801 | MF | 24 | site:saint-barth-saint-martin.gouv.fr Saint Martin recensement population | – |
| Q1802 | MF | 25 | site:saint-barth-saint-martin.gouv.fr Saint Martin météorologie climat | LA-663-391921833B70 |
| Q1803 | MF | 26 | site:saint-barth-saint-martin.gouv.fr Saint Martin assurance risques catastrophes | – |
| Q1804 | MF | 27 | site:saint-barth-saint-martin.gouv.fr Saint Martin santé sécurité travail | – |
| Q1805 | MF | 28 | site:saint-barth-saint-martin.gouv.fr Saint Martin plan continuité activité | LA-663-A42D59AF12BA |
| Q1806 | MF | 29 | site:saint-barth-saint-martin.gouv.fr Saint Martin retour expérience catastrophes inondations | – |
| Q1807 | MF | 30 | site:saint-barth-saint-martin.gouv.fr Saint Martin stratégie intelligence artificielle | – |
| Q1808 | GF | 1 | site:guyane.gouv.fr French Guiana prévention des violences sécurité | – |
| Q1809 | GF | 2 | site:guyane.gouv.fr French Guiana résultats élections | LA-254-BEC325BDD917 |
| Q1810 | GF | 3 | site:guyane.gouv.fr French Guiana conflits collectifs grèves travail | – |
| Q1811 | GF | 4 | site:guyane.gouv.fr French Guiana statistiques criminalité police | – |
| Q1812 | GF | 5 | site:guyane.gouv.fr French Guiana registre commerce sociétés | LA-254-1A0EA4B16A1F |
| Q1813 | GF | 6 | site:guyane.gouv.fr French Guiana jurisprudence décisions justice | – |
| Q1814 | GF | 7 | site:guyane.gouv.fr French Guiana stabilité financière banques | – |
| Q1815 | GF | 8 | site:guyane.gouv.fr French Guiana affaires étrangères protocole diplomatique | – |
| Q1816 | GF | 11 | site:guyane.gouv.fr French Guiana transport ferroviaire chemins de fer | – |
| Q1817 | GF | 12 | site:guyane.gouv.fr French Guiana résilience infrastructures | LA-254-C08979CD02C2 |
| Q1818 | GF | 13 | site:guyane.gouv.fr French Guiana surveillance pollution environnement | LA-254-D5595654C469 LA-254-C08979CD02C2 |
| Q1819 | GF | 14 | site:guyane.gouv.fr French Guiana surveillance santé publique | – |
| Q1820 | GF | 16 | site:guyane.gouv.fr French Guiana régulation télécommunications | – |
| Q1821 | GF | 19 | site:guyane.gouv.fr French Guiana permis construire réglementation bâtiment | – |
| Q1822 | GF | 20 | site:guyane.gouv.fr French Guiana autorisation manifestation sécurité événements | – |
| Q1823 | GF | 21 | site:guyane.gouv.fr French Guiana désinformation fausses nouvelles | – |
| Q1824 | GF | 22 | site:guyane.gouv.fr French Guiana éducation médias vérification information | – |
| Q1825 | GF | 23 | site:guyane.gouv.fr French Guiana journal officiel lois | – |
| Q1826 | GF | 26 | site:guyane.gouv.fr French Guiana assurance risques catastrophes | – |
| Q1827 | GF | 27 | site:guyane.gouv.fr French Guiana santé sécurité travail | – |
| Q1828 | GF | 28 | site:guyane.gouv.fr French Guiana plan continuité activité | – |
| Q1829 | GF | 29 | site:guyane.gouv.fr French Guiana retour expérience catastrophes inondations | – |
| Q1830 | PM | 1 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon prévention des violences sécurité | LA-666-B837340B06AB |
| Q1831 | PM | 2 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon résultats élections | LA-666-740B6BFD7D78 LA-666-D1B31B5424BF LA-666-FBE6B995E2B0 LA-666-E960336F6A45 |
| Q1832 | PM | 3 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon conflits collectifs grèves travail | – |
| Q1833 | PM | 4 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon statistiques criminalité police | – |
| Q1834 | PM | 5 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon registre commerce sociétés | – |
| Q1835 | PM | 6 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon jurisprudence décisions justice | – |
| Q1836 | PM | 7 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon stabilité financière banques | – |
| Q1837 | PM | 8 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon affaires étrangères protocole diplomatique | – |
| Q1838 | PM | 11 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon transport ferroviaire chemins de fer | – |
| Q1839 | PM | 12 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon résilience infrastructures | – |
| Q1840 | PM | 13 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon surveillance pollution environnement | LA-666-ADD20FCC6A91 |
| Q1841 | PM | 14 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon surveillance santé publique | – |
| Q1842 | PM | 15 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon protection civile gestion catastrophes | – |
| Q1843 | PM | 16 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon régulation télécommunications | – |
| Q1844 | PM | 19 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon permis construire réglementation bâtiment | LA-666-CBD6BCD670D2 LA-666-A8375882BD18 |
| Q1845 | PM | 20 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon autorisation manifestation sécurité événements | – |
| Q1846 | PM | 21 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon désinformation fausses nouvelles | – |
| Q1847 | PM | 22 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon éducation médias vérification information | – |
| Q1848 | PM | 23 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon journal officiel lois | – |
| Q1849 | PM | 24 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon recensement population | LA-666-DC2175C97125 LA-666-FB36D8A46A5F |
| Q1850 | PM | 25 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon météorologie climat | – |
| Q1851 | PM | 26 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon assurance risques catastrophes | – |
| Q1852 | PM | 27 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon santé sécurité travail | LA-666-EFF914C7B428 LA-666-58A625BF57D4 |
| Q1853 | PM | 28 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon plan continuité activité | LA-666-D5952B66151E |
| Q1854 | PM | 29 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon retour expérience catastrophes inondations | – |
| Q1855 | PM | 30 | site:saint-pierre-et-miquelon.gouv.fr Saint Pierre and Miquelon stratégie intelligence artificielle | – |
| Q1856 | BE | 1 | site:belgium.be prévention des violences sécurité | LA-056-45E80D03F7AF LA-056-B9C56BF57946 LA-056-B0ED953D5A53 LA-056-E0D728543121 LA-056-F6339CF597A9 LA-056-707935D01F5D LA-056-9C570B699552 |
| Q1857 | BE | 4 | site:belgium.be statistiques criminalité police | – |
| Q1858 | BE | 5 | site:belgium.be registre commerce sociétés | – |
| Q1859 | BE | 10 | site:belgium.be autorité portuaire maritime | – |
| Q1860 | BE | 11 | site:belgium.be transport ferroviaire chemins de fer | LA-056-E2704504C8D5 |
| Q1861 | BE | 12 | site:belgium.be résilience infrastructures | – |
| Q1862 | BE | 13 | site:belgium.be surveillance pollution environnement | LA-056-409A4D560FC3 LA-056-D14743264644 |
| Q1863 | BE | 15 | site:belgium.be protection civile gestion catastrophes | LA-056-235546AA2687 LA-056-D96FFC1DD83E |
| Q1864 | BE | 19 | site:belgium.be permis construire réglementation bâtiment | – |
| Q1865 | BE | 20 | site:belgium.be autorisation manifestation sécurité événements | LA-056-46C1F6C10414 LA-056-F9F977C256F8 LA-056-1EEF3213B811 LA-056-DC7F6491B398 |
| Q1866 | BE | 22 | site:belgium.be éducation médias vérification information | – |
| Q1867 | BE | 26 | site:belgium.be assurance risques catastrophes | – |
| Q1868 | BE | 28 | site:belgium.be plan continuité activité | – |
| Q1869 | BE | 29 | site:belgium.be retour expérience catastrophes inondations | – |
| Q1870 | FR | 1 | site:gouv.fr prévention des violences sécurité | LA-250-BE97C01DB155 |
| Q1871 | FR | 4 | site:gouv.fr statistiques criminalité police | LA-250-A29A1D34173F |
| Q1872 | FR | 5 | site:gouv.fr registre commerce sociétés | – |
| Q1873 | FR | 7 | site:gouv.fr stabilité financière banques | – |
| Q1874 | FR | 8 | site:gouv.fr affaires étrangères protocole diplomatique | LA-250-6CBDAF69F50B |
| Q1875 | FR | 15 | site:gouv.fr protection civile gestion catastrophes | LA-250-B29D57C629EF LA-250-09A31D56A0BE |
| Q1876 | FR | 19 | site:gouv.fr permis construire réglementation bâtiment | LA-250-847932921880 |
| Q1877 | FR | 20 | site:gouv.fr autorisation manifestation sécurité événements | LA-250-758E9FCA330E LA-250-5BF2C26C78AA LA-250-9F45946954AF LA-250-6CBDAF69F50B LA-250-14CF32480F05 LA-250-439861AA1433 LA-250-8CC778BF3725 LA-250-D8E2C8E0B813 LA-250-C81D2951F4E9 LA-250-9AB5839E4751 LA-250-78F56EF33014 LA-250-248656103963 |
| Q1878 | FR | 22 | site:gouv.fr éducation médias vérification information | LA-250-BB069B5BDED1 LA-250-251A2396AC50 LA-250-5C0EC952903C LA-250-A62768ADFBDB LA-250-4014058FD53C LA-250-1982E1D84AEE |
| Q1879 | FR | 25 | site:gouv.fr météorologie climat | – |
| Q1880 | FR | 26 | site:gouv.fr assurance risques catastrophes | LA-250-34FB7FC91525 |
| Q1881 | FR | 29 | site:gouv.fr retour expérience catastrophes inondations | LA-250-F19AA19E34B2 LA-250-B8ED0946D1A1 LA-250-519027B5988F |
| Q1882 | LU | 1 | site:public.lu prévention des violences sécurité | LA-442-05C206A0B6A7 LA-442-E8708C4074DB |
| Q1883 | LU | 4 | site:public.lu statistiques criminalité police | LA-442-8F1C3E5A7734 |
| Q1884 | LU | 5 | site:public.lu registre commerce sociétés | LA-442-5F6241894059 LA-442-BDB0146D3EF0 |
| Q1885 | LU | 8 | site:public.lu affaires étrangères protocole diplomatique | – |
| Q1886 | LU | 11 | site:public.lu transport ferroviaire chemins de fer | LA-442-3D5EDFF5B3B3 LA-442-5AE57DB9176E |
| Q1887 | LU | 12 | site:public.lu résilience infrastructures | – |
| Q1888 | LU | 13 | site:public.lu surveillance pollution environnement | LA-442-3736E92395D7 LA-442-A47FEF28D4C9 LA-442-EFF93E7854A5 |
| Q1889 | LU | 16 | site:public.lu régulation télécommunications | – |
| Q1890 | LU | 19 | site:public.lu permis construire réglementation bâtiment | LA-442-9AEE51F079E8 |
| Q1891 | LU | 20 | site:public.lu autorisation manifestation sécurité événements | LA-442-3F76F9926B4F LA-442-00DE18048953 |
| Q1892 | LU | 21 | site:public.lu désinformation fausses nouvelles | LA-442-10140BC9ECD1 |
| Q1893 | LU | 22 | site:public.lu éducation médias vérification information | – |
| Q1894 | LU | 26 | site:public.lu assurance risques catastrophes | – |
| Q1895 | LU | 27 | site:public.lu santé sécurité travail | LA-442-244F1D621CA9 LA-442-1A1F37EFB059 LA-442-05CBC6F215B7 LA-442-41B48214DC18 LA-442-FD0B4C47282E |
| Q1896 | LU | 28 | site:public.lu plan continuité activité | – |
| Q1897 | LU | 29 | site:public.lu retour expérience catastrophes inondations | – |
| Q1898 | MC | 1 | site:gouv.mc prévention des violences sécurité | LA-492-F5E4B1AA470A LA-492-FF7D57BE5489 LA-492-284BD54B58CD LA-492-4B85B58A0C48 LA-492-E149D3157CA6 |
| Q1899 | MC | 2 | site:gouv.mc résultats élections | LA-492-758C231125DA |
| Q1900 | MC | 3 | site:gouv.mc conflits collectifs grèves travail | LA-492-973C2B465C07 LA-492-C3254873F625 |
| Q1901 | MC | 4 | site:gouv.mc statistiques criminalité police | – |
| Q1902 | MC | 5 | site:gouv.mc registre commerce sociétés | – |
| Q1903 | MC | 6 | site:gouv.mc jurisprudence décisions justice | – |
| Q1904 | MC | 7 | site:gouv.mc stabilité financière banques | – |
| Q1905 | MC | 8 | site:gouv.mc affaires étrangères protocole diplomatique | – |
| Q1906 | MC | 11 | site:gouv.mc transport ferroviaire chemins de fer | – |
| Q1907 | MC | 12 | site:gouv.mc résilience infrastructures | – |
| Q1908 | MC | 13 | site:gouv.mc surveillance pollution environnement | – |
| Q1909 | MC | 15 | site:gouv.mc protection civile gestion catastrophes | – |
| Q1910 | MC | 17 | site:gouv.mc statistiques commerce douanes | – |
| Q1911 | MC | 18 | site:gouv.mc qualité eau potable | LA-492-979533E82BA6 |
| Q1912 | MC | 19 | site:gouv.mc permis construire réglementation bâtiment | – |
| Q1913 | MC | 20 | site:gouv.mc autorisation manifestation sécurité événements | – |
| Q1914 | MC | 21 | site:gouv.mc désinformation fausses nouvelles | – |
| Q1915 | MC | 22 | site:gouv.mc éducation médias vérification information | – |
| Q1916 | MC | 23 | site:gouv.mc journal officiel lois | – |
| Q1917 | MC | 25 | site:gouv.mc météorologie climat | – |
| Q1918 | MC | 26 | site:gouv.mc assurance risques catastrophes | – |
| Q1919 | MC | 27 | site:gouv.mc santé sécurité travail | – |
| Q1920 | MC | 28 | site:gouv.mc plan continuité activité | – |
| Q1921 | MC | 29 | site:gouv.mc retour expérience catastrophes inondations | – |
| Q1922 | NC | 1 | site:gouv.nc prévention des violences sécurité | LA-540-193F1B643B64 LA-540-795EC07340E9 LA-540-85BABAF52AD7 |
| Q1923 | NC | 2 | site:gouv.nc résultats élections | LA-540-9291C97B6147 |
| Q1924 | NC | 3 | site:gouv.nc conflits collectifs grèves travail | LA-540-F2CB95496660 |
| Q1925 | NC | 4 | site:gouv.nc statistiques criminalité police | – |
| Q1926 | NC | 6 | site:gouv.nc jurisprudence décisions justice | LA-540-BA89ED1D0C61 LA-540-3139B4CEB6D7 |
| Q1927 | NC | 7 | site:gouv.nc stabilité financière banques | – |
| Q1928 | NC | 8 | site:gouv.nc affaires étrangères protocole diplomatique | – |
| Q1929 | NC | 11 | site:gouv.nc transport ferroviaire chemins de fer | – |
| Q1930 | NC | 12 | site:gouv.nc résilience infrastructures | – |
| Q1931 | NC | 13 | site:gouv.nc surveillance pollution environnement | LA-540-BD2BD9865C72 |
| Q1932 | NC | 14 | site:gouv.nc surveillance santé publique | – |
| Q1933 | NC | 15 | site:gouv.nc protection civile gestion catastrophes | LA-540-3073CCFEDF9A |
| Q1934 | NC | 16 | site:gouv.nc régulation télécommunications | LA-540-F8B2C9BA2827 |
| Q1935 | NC | 18 | site:gouv.nc qualité eau potable | LA-540-2E3A26CAAED3 |
| Q1936 | NC | 19 | site:gouv.nc permis construire réglementation bâtiment | – |
| Q1937 | NC | 20 | site:gouv.nc autorisation manifestation sécurité événements | – |
| Q1938 | NC | 21 | site:gouv.nc désinformation fausses nouvelles | – |
| Q1939 | NC | 22 | site:gouv.nc éducation médias vérification information | – |
| Q1940 | NC | 24 | site:gouv.nc recensement population | – |
| Q1941 | NC | 26 | site:gouv.nc assurance risques catastrophes | – |
| Q1942 | NC | 27 | site:gouv.nc santé sécurité travail | – |
| Q1943 | NC | 28 | site:gouv.nc plan continuité activité | LA-540-493484A5829D |
| Q1944 | NC | 29 | site:gouv.nc retour expérience catastrophes inondations | – |
| Q1945 | NC | 30 | site:gouv.nc stratégie intelligence artificielle | – |
| Q1946 | PF | 1 | site:service-public.pf prévention des violences sécurité | LA-258-2B08BB492663 |
| Q1947 | PF | 2 | site:service-public.pf résultats élections | – |
| Q1948 | PF | 3 | site:service-public.pf conflits collectifs grèves travail | – |
| Q1949 | PF | 4 | site:service-public.pf statistiques criminalité police | – |
| Q1950 | PF | 5 | site:service-public.pf registre commerce sociétés | LA-258-D59F8E60D897 LA-258-EDA7EF78FC33 |
| Q1951 | PF | 6 | site:service-public.pf jurisprudence décisions justice | – |
| Q1952 | PF | 7 | site:service-public.pf stabilité financière banques | – |
| Q1953 | PF | 8 | site:service-public.pf affaires étrangères protocole diplomatique | – |
| Q1954 | PF | 11 | site:service-public.pf transport ferroviaire chemins de fer | – |
| Q1955 | PF | 12 | site:service-public.pf résilience infrastructures | – |
| Q1956 | PF | 13 | site:service-public.pf surveillance pollution environnement | LA-258-CB8DDD7CCE03 |
| Q1957 | PF | 15 | site:service-public.pf protection civile gestion catastrophes | – |
| Q1958 | PF | 16 | site:service-public.pf régulation télécommunications | LA-258-51ACC5EEF40C |
| Q1959 | PF | 19 | site:service-public.pf permis construire réglementation bâtiment | LA-258-F35738E0DEF2 LA-258-9AFAAF653940 LA-258-2B70BECCB106 |
| Q1960 | PF | 20 | site:service-public.pf autorisation manifestation sécurité événements | – |
| Q1961 | PF | 21 | site:service-public.pf désinformation fausses nouvelles | – |
| Q1962 | PF | 22 | site:service-public.pf éducation médias vérification information | – |
| Q1963 | PF | 23 | site:service-public.pf journal officiel lois | LA-258-8A4A453C77AC |
| Q1964 | PF | 24 | site:service-public.pf recensement population | LA-258-DBAD35B8846E |
| Q1965 | PF | 26 | site:service-public.pf assurance risques catastrophes | – |
| Q1966 | PF | 27 | site:service-public.pf santé sécurité travail | LA-258-DBDD52845522 |
| Q1967 | PF | 28 | site:service-public.pf plan continuité activité | – |
| Q1968 | PF | 29 | site:service-public.pf retour expérience catastrophes inondations | – |
| Q1969 | PF | 30 | site:service-public.pf stratégie intelligence artificielle | – |
| Q1970 | WF | 1 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands prévention des violences sécurité | – |
| Q1971 | WF | 2 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands résultats élections | LA-876-59BEF6EE0604 LA-876-38EB9D4CB8BA LA-876-2E7D336BE7A3 |
| Q1972 | WF | 3 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands conflits collectifs grèves travail | – |
| Q1973 | WF | 4 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands statistiques criminalité police | – |
| Q1974 | WF | 5 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands registre commerce sociétés | – |
| Q1975 | WF | 6 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands jurisprudence décisions justice | – |
| Q1976 | WF | 7 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands stabilité financière banques | – |
| Q1977 | WF | 8 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands affaires étrangères protocole diplomatique | – |
| Q1978 | WF | 11 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands transport ferroviaire chemins de fer | – |
| Q1979 | WF | 12 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands résilience infrastructures | LA-876-6EC93E9A3543 LA-876-42541DE900E3 |
| Q1980 | WF | 13 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands surveillance pollution environnement | – |
| Q1981 | WF | 14 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands surveillance santé publique | – |
| Q1982 | WF | 15 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands protection civile gestion catastrophes | LA-876-983A29136EB3 LA-876-3985A775F0E1 |
| Q1983 | WF | 16 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands régulation télécommunications | LA-876-1FCEEC66B51E |
| Q1984 | WF | 19 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands permis construire réglementation bâtiment | LA-876-43A9D608BE13 |
| Q1985 | WF | 20 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands autorisation manifestation sécurité événements | – |
| Q1986 | WF | 21 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands désinformation fausses nouvelles | – |
| Q1987 | WF | 22 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands éducation médias vérification information | – |
| Q1988 | WF | 24 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands recensement population | LA-876-7D7902549328 LA-876-93B302B2BE23 LA-876-A8876C9652C7 LA-876-0F9D6F50A739 LA-876-305C51633748 LA-876-9276E25AEA88 LA-876-AB3A6E765B34 LA-876-6F5C7EFA4E17 |
| Q1989 | WF | 25 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands météorologie climat | LA-876-841D4B605586 |
| Q1990 | WF | 26 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands assurance risques catastrophes | – |
| Q1991 | WF | 27 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands santé sécurité travail | – |
| Q1992 | WF | 28 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands plan continuité activité | LA-876-3888497C519A LA-876-7545CE19DAD4 |
| Q1993 | WF | 29 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands retour expérience catastrophes inondations | – |
| Q1994 | WF | 30 | site:wallis-et-futuna.gouv.fr Wallis and Futuna Islands stratégie intelligence artificielle | – |
| Q1995 | GQ | 1 | site:gq prevención violencia seguridad ciudadana | – |
| Q1996 | GQ | 4 | site:gq estadísticas delitos policía | – |
| Q1997 | GQ | 5 | site:gq registro mercantil empresas | – |
| Q1998 | GQ | 11 | site:gq transporte ferroviario ferrocarril | – |
| Q1999 | GQ | 12 | site:gq infraestructura resiliente | – |
| Q2000 | GQ | 13 | site:gq monitoreo contaminación ambiental | – |
| Q2001 | GQ | 15 | site:gq protección civil gestión desastres | – |
| Q2002 | GQ | 17 | site:gq estadísticas comercio aduanas | – |
| Q2003 | GQ | 19 | site:gq licencia construcción reglamento edificaciones | – |
| Q2004 | GQ | 20 | site:gq permiso eventos masivos seguridad | – |
| Q2005 | GQ | 21 | site:gq desinformación noticias falsas | – |
| Q2006 | GQ | 22 | site:gq alfabetización mediática verificación información | – |
| Q2007 | GQ | 23 | site:gq diario oficial legislación | LA-226-5B0060A93900 LA-226-7C8B0A0F3AA5 |
| Q2008 | GQ | 25 | site:gq meteorología clima | – |
| Q2009 | GQ | 26 | site:gq seguros riesgos desastres | – |
| Q2010 | GQ | 27 | site:gq seguridad salud laboral | – |
| Q2011 | GQ | 28 | site:gq plan continuidad operativa | – |
| Q2012 | GQ | 29 | site:gq lecciones aprendidas desastres inundaciones | – |
| Q2013 | CU | 1 | site:gob.cu prevención violencia seguridad ciudadana | – |
| Q2014 | CU | 2 | site:gob.cu resultados electorales | – |
| Q2015 | CU | 3 | site:gob.cu conflictos laborales huelgas | – |
| Q2016 | CU | 4 | site:gob.cu estadísticas delitos policía | – |
| Q2017 | CU | 5 | site:gob.cu registro mercantil empresas | – |
| Q2018 | CU | 6 | site:gob.cu jurisprudencia sentencias judiciales | – |
| Q2019 | CU | 7 | site:gob.cu estabilidad financiera bancos | – |
| Q2020 | CU | 10 | site:gob.cu autoridad portuaria marítima | – |
| Q2021 | CU | 11 | site:gob.cu transporte ferroviario ferrocarril | – |
| Q2022 | CU | 13 | site:gob.cu monitoreo contaminación ambiental | – |
| Q2023 | CU | 19 | site:gob.cu licencia construcción reglamento edificaciones | – |
| Q2024 | CU | 20 | site:gob.cu permiso eventos masivos seguridad | – |
| Q2025 | CU | 21 | site:gob.cu desinformación noticias falsas | – |
| Q2026 | CU | 22 | site:gob.cu alfabetización mediática verificación información | – |
| Q2027 | CU | 25 | site:gob.cu meteorología clima | LA-192-CCDFFF1EE187 |
| Q2028 | CU | 26 | site:gob.cu seguros riesgos desastres | – |
| Q2029 | CU | 27 | site:gob.cu seguridad salud laboral | – |
| Q2030 | CU | 28 | site:gob.cu plan continuidad operativa | – |
| Q2031 | CU | 29 | site:gob.cu lecciones aprendidas desastres inundaciones | – |
| Q2032 | DO | 1 | site:gob.do prevención violencia seguridad ciudadana | LA-214-28BBB157C972 |
| Q2033 | DO | 3 | site:gob.do conflictos laborales huelgas | – |
| Q2034 | DO | 5 | site:gob.do registro mercantil empresas | LA-214-C2C0741421E9 |
| Q2035 | DO | 6 | site:gob.do jurisprudencia sentencias judiciales | LA-214-5E18F91B02C5 |
| Q2036 | DO | 8 | site:gob.do protocolo diplomático relaciones exteriores | LA-214-7FB0A6DD58DF |
| Q2037 | DO | 11 | site:gob.do transporte ferroviario ferrocarril | – |
| Q2038 | DO | 12 | site:gob.do infraestructura resiliente | – |
| Q2039 | DO | 13 | site:gob.do monitoreo contaminación ambiental | LA-214-AA301EB45F02 |
| Q2040 | DO | 19 | site:gob.do licencia construcción reglamento edificaciones | LA-214-69E4C33DE9EC LA-214-CF06B2372B1E LA-214-96E7FDF8CDF1 LA-214-A09A4CD1D663 LA-214-EFE5F819F291 LA-214-D82729A2AD7C LA-214-E7E873044EC3 |
| Q2041 | DO | 20 | site:gob.do permiso eventos masivos seguridad | – |
| Q2042 | DO | 22 | site:gob.do alfabetización mediática verificación información | LA-214-F0DC3C8D3172 LA-214-3B17F4BB07F7 |
| Q2043 | DO | 24 | site:gob.do censo población | – |
| Q2044 | DO | 25 | site:gob.do meteorología clima | – |
| Q2045 | DO | 27 | site:gob.do seguridad salud laboral | LA-214-E1BA154FDF4C LA-214-BC632D15241C |
| Q2046 | DO | 28 | site:gob.do plan continuidad operativa | LA-214-D395BB3205F8 LA-214-09A2792740DA |
| Q2047 | DO | 29 | site:gob.do lecciones aprendidas desastres inundaciones | – |
| Q2048 | PR | 4 | site:pr.gov estadísticas delitos policía | LA-630-54C7A438221C |
| Q2049 | PR | 5 | site:pr.gov registro mercantil empresas | – |
| Q2050 | PR | 6 | site:pr.gov jurisprudencia sentencias judiciales | LA-630-2CBF8BFCE165 |
| Q2051 | PR | 7 | site:pr.gov estabilidad financiera bancos | – |
| Q2052 | PR | 8 | site:pr.gov protocolo diplomático relaciones exteriores | – |
| Q2053 | PR | 11 | site:pr.gov transporte ferroviario ferrocarril | – |
| Q2054 | PR | 12 | site:pr.gov infraestructura resiliente | LA-630-5B93175EDE0B |
| Q2055 | PR | 17 | site:pr.gov estadísticas comercio aduanas | LA-630-47BA22024E2A LA-630-3338493C1682 |
| Q2056 | PR | 20 | site:pr.gov permiso eventos masivos seguridad | – |
| Q2057 | PR | 21 | site:pr.gov desinformación noticias falsas | – |
| Q2058 | PR | 22 | site:pr.gov alfabetización mediática verificación información | LA-630-A5D3D4C9D3FB |
| Q2059 | PR | 25 | site:pr.gov meteorología clima | – |
| Q2060 | PR | 27 | site:pr.gov seguridad salud laboral | LA-630-3103EEF0F217 |
| Q2061 | CR | 1 | site:go.cr prevención violencia seguridad ciudadana | – |
| Q2062 | CR | 4 | site:go.cr estadísticas delitos policía | CT-188-5A91B1D51D |
| Q2063 | CR | 5 | site:go.cr registro mercantil empresas | – |
| Q2064 | CR | 8 | site:go.cr protocolo diplomático relaciones exteriores | – |
| Q2065 | CR | 10 | site:go.cr autoridad portuaria marítima | – |
| Q2066 | CR | 11 | site:go.cr transporte ferroviario ferrocarril | – |
| Q2067 | CR | 19 | site:go.cr licencia construcción reglamento edificaciones | LA-188-AC772FBEF110 LA-188-19ACED7A3294 LA-188-620B7C57CFA2 |
| Q2068 | CR | 20 | site:go.cr permiso eventos masivos seguridad | LA-188-00A72D443028 |
| Q2069 | CR | 21 | site:go.cr desinformación noticias falsas | LA-188-8EDBDC9A573A LA-188-9D5FCD0DCC28 |
| Q2070 | CR | 22 | site:go.cr alfabetización mediática verificación información | – |
| Q2071 | CR | 25 | site:go.cr meteorología clima | – |
| Q2072 | CR | 26 | site:go.cr seguros riesgos desastres | – |
| Q2073 | CR | 28 | site:go.cr plan continuidad operativa | LA-188-840961697E03 LA-188-4E6A87616E3E LA-188-F303561E5C6E LA-188-A1A53E4A52A6 |
| Q2074 | CR | 29 | site:go.cr lecciones aprendidas desastres inundaciones | LA-188-57DB4C2C1C49 |
| Q2075 | SV | 4 | site:gob.sv estadísticas delitos policía | – |
| Q2076 | SV | 5 | site:gob.sv registro mercantil empresas | – |
| Q2077 | SV | 7 | site:gob.sv estabilidad financiera bancos | – |
| Q2078 | SV | 8 | site:gob.sv protocolo diplomático relaciones exteriores | – |
| Q2079 | SV | 10 | site:gob.sv autoridad portuaria marítima | LA-222-07913AC8D81D |
| Q2080 | SV | 11 | site:gob.sv transporte ferroviario ferrocarril | – |
| Q2081 | SV | 12 | site:gob.sv infraestructura resiliente | – |
| Q2082 | SV | 20 | site:gob.sv permiso eventos masivos seguridad | LA-222-DB94566FFC45 |
| Q2083 | SV | 21 | site:gob.sv desinformación noticias falsas | – |
| Q2084 | SV | 22 | site:gob.sv alfabetización mediática verificación información | – |
| Q2085 | SV | 26 | site:gob.sv seguros riesgos desastres | LA-222-2E9CCCD34AC2 |
| Q2086 | SV | 27 | site:gob.sv seguridad salud laboral | – |
| Q2087 | SV | 28 | site:gob.sv plan continuidad operativa | LA-222-643DED38E14D LA-222-7AA60A09AAE9 |
| Q2088 | GT | 4 | site:gob.gt estadísticas delitos policía | LA-320-734AAE241B60 |
| Q2089 | GT | 8 | site:gob.gt protocolo diplomático relaciones exteriores | – |
| Q2090 | GT | 10 | site:gob.gt autoridad portuaria marítima | – |
| Q2091 | GT | 11 | site:gob.gt transporte ferroviario ferrocarril | – |
| Q2092 | GT | 12 | site:gob.gt infraestructura resiliente | – |
| Q2093 | GT | 15 | site:gob.gt protección civil gestión desastres | – |
| Q2094 | GT | 19 | site:gob.gt licencia construcción reglamento edificaciones | LA-320-45AE47C1C820 LA-320-D2E661A69DE0 LA-320-9DC5DB48F38B LA-320-7BC071413ECE |
| Q2095 | GT | 21 | site:gob.gt desinformación noticias falsas | LA-320-3DB7DD8A1685 |
| Q2096 | GT | 22 | site:gob.gt alfabetización mediática verificación información | – |
| Q2097 | GT | 23 | site:gob.gt diario oficial legislación | LA-320-D45633E3C8F2 |
| Q2098 | GT | 24 | site:gob.gt censo población | LA-320-126C47289F78 |
| Q2099 | GT | 26 | site:gob.gt seguros riesgos desastres | – |
| Q2100 | GT | 27 | site:gob.gt seguridad salud laboral | LA-320-6DC56B9A8B49 LA-320-BE9E49598416 |
| Q2101 | GT | 28 | site:gob.gt plan continuidad operativa | LA-320-7F8E1B532247 LA-320-3D9B31C51FDD LA-320-10E01F4D2490 LA-320-ED4AE4DE05C0 |
| Q2102 | HN | 4 | site:gob.hn estadísticas delitos policía | LA-340-67A2051D44ED |
| Q2103 | HN | 5 | site:gob.hn registro mercantil empresas | LA-340-5B5407688C3A LA-340-8C4DBFB397D8 |
| Q2104 | HN | 8 | site:gob.hn protocolo diplomático relaciones exteriores | – |
| Q2105 | HN | 10 | site:gob.hn autoridad portuaria marítima | – |
| Q2106 | HN | 12 | site:gob.hn infraestructura resiliente | – |
| Q2107 | HN | 13 | site:gob.hn monitoreo contaminación ambiental | LA-340-FCB75F1DD9D1 |
| Q2108 | HN | 19 | site:gob.hn licencia construcción reglamento edificaciones | – |
| Q2109 | HN | 20 | site:gob.hn permiso eventos masivos seguridad | – |
| Q2110 | HN | 22 | site:gob.hn alfabetización mediática verificación información | – |
| Q2111 | HN | 24 | site:gob.hn censo población | LA-340-D9FE7605CEA1 LA-340-881D674CA235 |
| Q2112 | HN | 28 | site:gob.hn plan continuidad operativa | LA-340-07A96C7AA1CA |
| Q2113 | HN | 29 | site:gob.hn lecciones aprendidas desastres inundaciones | – |
| Q2114 | HN | 30 | site:gob.hn estrategia inteligencia artificial | LA-340-07E880BC6F4E LA-340-1D061B7AA917 LA-340-12449FC13061 LA-340-7B2A2A570895 LA-340-A604F7380BE2 LA-340-1A30545F5E44 LA-340-98B5CD117A62 LA-340-EAA7A5CBD6FE |
| Q2115 | MX | 5 | site:gob.mx registro mercantil empresas | – |
| Q2116 | MX | 12 | site:gob.mx infraestructura resiliente | – |
| Q2117 | MX | 18 | site:gob.mx calidad agua potable | LA-484-CF3CA8338C1B LA-484-A562566CA835 LA-484-44F3DD313814 LA-484-0573EF520A4F |
| Q2118 | MX | 21 | site:gob.mx desinformación noticias falsas | LA-484-8F3F9C7D6387 LA-484-76D8402F08A8 LA-484-00BB4CED0CA8 LA-484-D924586867C8 |
| Q2119 | MX | 26 | site:gob.mx seguros riesgos desastres | – |
| Q2120 | MX | 27 | site:gob.mx seguridad salud laboral | LA-484-65674D5C609B |
| Q2121 | MX | 29 | site:gob.mx lecciones aprendidas desastres inundaciones | LA-484-052BB3443FC3 LA-484-2CEC58770E24 LA-484-5B6E3DE72CDC |
| Q2122 | NI | 1 | site:gob.ni prevención violencia seguridad ciudadana | LA-558-8BCA94FB3ED2 |
| Q2123 | NI | 3 | site:gob.ni conflictos laborales huelgas | – |
| Q2124 | NI | 4 | site:gob.ni estadísticas delitos policía | LA-558-C0C061E98907 |
| Q2125 | NI | 5 | site:gob.ni registro mercantil empresas | – |
| Q2126 | NI | 8 | site:gob.ni protocolo diplomático relaciones exteriores | – |
| Q2127 | NI | 10 | site:gob.ni autoridad portuaria marítima | – |
| Q2128 | NI | 11 | site:gob.ni transporte ferroviario ferrocarril | – |
| Q2129 | NI | 12 | site:gob.ni infraestructura resiliente | LA-558-1158E69A7786 LA-558-CDA37B32807C |
| Q2130 | NI | 13 | site:gob.ni monitoreo contaminación ambiental | – |
| Q2131 | NI | 15 | site:gob.ni protección civil gestión desastres | – |
| Q2132 | NI | 19 | site:gob.ni licencia construcción reglamento edificaciones | – |
| Q2133 | NI | 20 | site:gob.ni permiso eventos masivos seguridad | – |
| Q2134 | NI | 21 | site:gob.ni desinformación noticias falsas | – |
| Q2135 | NI | 22 | site:gob.ni alfabetización mediática verificación información | – |
| Q2136 | NI | 28 | site:gob.ni plan continuidad operativa | – |
| Q2137 | PA | 5 | site:gob.pa registro mercantil empresas | – |
| Q2138 | PA | 12 | site:gob.pa infraestructura resiliente | LA-591-D2CA2CF28C8C LA-591-52D4ED9E124C |
| Q2139 | PA | 13 | site:gob.pa monitoreo contaminación ambiental | LA-591-AB4404319F63 |
| Q2140 | PA | 18 | site:gob.pa calidad agua potable | LA-591-AB4404319F63 |
| Q2141 | PA | 19 | site:gob.pa licencia construcción reglamento edificaciones | – |
| Q2142 | PA | 22 | site:gob.pa alfabetización mediática verificación información | – |
| Q2143 | PA | 23 | site:gob.pa diario oficial legislación | – |
| Q2144 | PA | 26 | site:gob.pa seguros riesgos desastres | LA-591-B4DD76B5FA89 |
| Q2145 | PA | 28 | site:gob.pa plan continuidad operativa | LA-591-D24F557CCD61 |
| Q2146 | PA | 29 | site:gob.pa lecciones aprendidas desastres inundaciones | LA-591-A79DBD88DFE4 |
| Q2147 | AR | 1 | site:gob.ar prevención violencia seguridad ciudadana | – |
| Q2148 | AR | 5 | site:gob.ar registro mercantil empresas | – |
| Q2149 | AR | 8 | site:gob.ar protocolo diplomático relaciones exteriores | – |
| Q2150 | AR | 13 | site:gob.ar monitoreo contaminación ambiental | LA-032-4E9DB6F136A3 LA-032-233063CAE62D LA-032-AADAFD0EE697 |
| Q2151 | AR | 15 | site:gob.ar protección civil gestión desastres | LA-032-38BB03814FB8 LA-032-15C51083A4CC LA-032-CD354D0D4968 LA-032-6EBBA6AED322 LA-032-8C65F77CD36C LA-032-81510579050B LA-032-BBC1401EBD56 |
| Q2152 | AR | 25 | site:gob.ar meteorología clima | – |
| Q2153 | AR | 26 | site:gob.ar seguros riesgos desastres | – |
| Q2154 | AR | 27 | site:gob.ar seguridad salud laboral | – |
| Q2155 | AR | 28 | site:gob.ar plan continuidad operativa | – |
| Q2156 | BO | 1 | site:gob.bo prevención violencia seguridad ciudadana | LA-068-0FF7291C4104 LA-068-DD1AE642F11C LA-068-AC5112362D68 |
| Q2157 | BO | 3 | site:gob.bo conflictos laborales huelgas | LA-068-6A34F0CC914F LA-068-967B2C3AA9DE |
| Q2158 | BO | 4 | site:gob.bo estadísticas delitos policía | – |
| Q2159 | BO | 5 | site:gob.bo registro mercantil empresas | – |
| Q2160 | BO | 8 | site:gob.bo protocolo diplomático relaciones exteriores | – |
| Q2161 | BO | 12 | site:gob.bo infraestructura resiliente | – |
| Q2162 | BO | 15 | site:gob.bo protección civil gestión desastres | LA-068-012DA817AB13 |
| Q2163 | BO | 19 | site:gob.bo licencia construcción reglamento edificaciones | – |
| Q2164 | BO | 20 | site:gob.bo permiso eventos masivos seguridad | – |
| Q2165 | BO | 22 | site:gob.bo alfabetización mediática verificación información | – |
| Q2166 | BO | 23 | site:gob.bo diario oficial legislación | – |
| Q2167 | BO | 24 | site:gob.bo censo población | – |
| Q2168 | BO | 26 | site:gob.bo seguros riesgos desastres | – |
| Q2169 | BO | 27 | site:gob.bo seguridad salud laboral | – |
| Q2170 | BO | 28 | site:gob.bo plan continuidad operativa | LA-068-F16F087A948D LA-068-22ED081D296B LA-068-C3F1DB283B74 LA-068-D51988BDCF31 |
| Q2171 | BO | 29 | site:gob.bo lecciones aprendidas desastres inundaciones | LA-068-EBA59A4F2CFB |
| Q2172 | CL | 1 | site:gob.cl prevención violencia seguridad ciudadana | LA-152-85A62E6A5F85 LA-152-E8B64988729A |
| Q2173 | CL | 2 | site:gob.cl resultados electorales | – |
| Q2174 | CL | 4 | site:gob.cl estadísticas delitos policía | LA-152-B6E2A2457AA4 LA-152-38AB4F6461B0 |
| Q2175 | CL | 5 | site:gob.cl registro mercantil empresas | LA-152-3DA2FEE9818D |
| Q2176 | CL | 8 | site:gob.cl protocolo diplomático relaciones exteriores | – |
| Q2177 | CL | 10 | site:gob.cl autoridad portuaria marítima | LA-152-D6CD7537BEED |
| Q2178 | CL | 11 | site:gob.cl transporte ferroviario ferrocarril | – |
| Q2179 | CL | 15 | site:gob.cl protección civil gestión desastres | – |
| Q2180 | CL | 19 | site:gob.cl licencia construcción reglamento edificaciones | – |
| Q2181 | CL | 22 | site:gob.cl alfabetización mediática verificación información | LA-152-5D0CD74B8244 |
| Q2182 | CL | 26 | site:gob.cl seguros riesgos desastres | – |
| Q2183 | CL | 28 | site:gob.cl plan continuidad operativa | LA-152-824C5F195F82 LA-152-7D539E246AA0 LA-152-D7C6BDCBCB50 |
| Q2184 | CL | 29 | site:gob.cl lecciones aprendidas desastres inundaciones | LA-152-415FD7A77BD1 LA-152-C6ABF7C425FE |
| Q2185 | CO | 1 | site:gov.co prevención violencia seguridad ciudadana | – |
| Q2186 | CO | 5 | site:gov.co registro mercantil empresas | LA-170-656A173C0525 LA-170-E59E4E7B539E |
| Q2187 | CO | 7 | site:gov.co estabilidad financiera bancos | LA-170-453EC0FF2BAF LA-170-636299BCB7A3 LA-170-A364EB753087 |
| Q2188 | CO | 8 | site:gov.co protocolo diplomático relaciones exteriores | – |
| Q2189 | CO | 10 | site:gov.co autoridad portuaria marítima | – |
| Q2190 | CO | 15 | site:gov.co protección civil gestión desastres | LA-170-5028665654D7 |
| Q2191 | CO | 19 | site:gov.co licencia construcción reglamento edificaciones | LA-170-799C7F790167 |
| Q2192 | CO | 22 | site:gov.co alfabetización mediática verificación información | LA-170-982895D0D8CB LA-170-350502D69391 LA-170-E3400E601B3C LA-170-50277CEEC1C9 LA-170-9AF899E661DE |
| Q2193 | CO | 26 | site:gov.co seguros riesgos desastres | – |
| Q2194 | CO | 28 | site:gov.co plan continuidad operativa | LA-170-A26B5F04DD98 LA-170-CEB2D5502D41 LA-170-2E84D7A51E2C LA-170-E4ADEBA26928 |
| Q2195 | EC | 1 | site:gob.ec prevención violencia seguridad ciudadana | – |
| Q2196 | EC | 3 | site:gob.ec conflictos laborales huelgas | – |
| Q2197 | EC | 5 | site:gob.ec registro mercantil empresas | LA-218-321244792FF0 LA-218-CDE281234A60 |
| Q2198 | EC | 7 | site:gob.ec estabilidad financiera bancos | LA-218-8228A6B6E6B3 LA-218-7B1201DC2519 LA-218-B2E298B2115D |
| Q2199 | EC | 8 | site:gob.ec protocolo diplomático relaciones exteriores | LA-218-0AB700144B27 LA-218-DD20298D7F7C |
| Q2200 | EC | 10 | site:gob.ec autoridad portuaria marítima | – |
| Q2201 | EC | 13 | site:gob.ec monitoreo contaminación ambiental | – |
| Q2202 | EC | 15 | site:gob.ec protección civil gestión desastres | – |
| Q2203 | EC | 19 | site:gob.ec licencia construcción reglamento edificaciones | LA-218-CDF71FC52B9D |
| Q2204 | EC | 20 | site:gob.ec permiso eventos masivos seguridad | LA-218-A2E010A7007D LA-218-414A02C4BA77 LA-218-F38384AD13FD LA-218-7F06782C8DA4 LA-218-B4CCC31F97B1 |
| Q2205 | EC | 22 | site:gob.ec alfabetización mediática verificación información | LA-218-CC5BC8BF7865 |
| Q2206 | EC | 23 | site:gob.ec diario oficial legislación | – |
| Q2207 | EC | 25 | site:gob.ec meteorología clima | – |
| Q2208 | EC | 27 | site:gob.ec seguridad salud laboral | LA-218-11F5F3DB4E94 |
| Q2209 | EC | 28 | site:gob.ec plan continuidad operativa | LA-218-1624786073A6 |
| Q2210 | EC | 29 | site:gob.ec lecciones aprendidas desastres inundaciones | – |
| Q2211 | PY | 1 | site:gov.py prevención violencia seguridad ciudadana | LA-600-A9D49C43A634 LA-600-759A9F2CBCC1 |
| Q2212 | PY | 3 | site:gov.py conflictos laborales huelgas | – |
| Q2213 | PY | 4 | site:gov.py estadísticas delitos policía | – |
| Q2214 | PY | 5 | site:gov.py registro mercantil empresas | – |
| Q2215 | PY | 8 | site:gov.py protocolo diplomático relaciones exteriores | LA-600-289AE69D6055 |
| Q2216 | PY | 10 | site:gov.py autoridad portuaria marítima | – |
| Q2217 | PY | 11 | site:gov.py transporte ferroviario ferrocarril | – |
| Q2218 | PY | 12 | site:gov.py infraestructura resiliente | LA-600-5FCF9C80D44C |
| Q2219 | PY | 15 | site:gov.py protección civil gestión desastres | – |
| Q2220 | PY | 19 | site:gov.py licencia construcción reglamento edificaciones | LA-600-3D4FD1959FFC |
| Q2221 | PY | 20 | site:gov.py permiso eventos masivos seguridad | LA-600-BE36D2C01BF9 LA-600-79D9C3E761DD LA-600-BED11DDF1C4F LA-600-B9672F875689 LA-600-43BDC30C182B LA-600-E97A8AD4E81D LA-600-99DE22726873 LA-600-7DDD6A676D81 LA-600-4BC3FD6FDD1B |
| Q2222 | PY | 22 | site:gov.py alfabetización mediática verificación información | LA-600-3980F283441D |
| Q2223 | PY | 23 | site:gov.py diario oficial legislación | LA-600-189D79FD6403 |
| Q2224 | PY | 26 | site:gov.py seguros riesgos desastres | – |
| Q2225 | PY | 27 | site:gov.py seguridad salud laboral | LA-600-4E2D5F1AC1E2 |
| Q2226 | PY | 28 | site:gov.py plan continuidad operativa | – |
| Q2227 | PE | 1 | site:gob.pe prevención violencia seguridad ciudadana | LA-604-F85238FE412B |
| Q2228 | PE | 4 | site:gob.pe estadísticas delitos policía | – |
| Q2229 | PE | 5 | site:gob.pe registro mercantil empresas | – |
| Q2230 | PE | 8 | site:gob.pe protocolo diplomático relaciones exteriores | – |
| Q2231 | PE | 12 | site:gob.pe infraestructura resiliente | – |
| Q2232 | PE | 15 | site:gob.pe protección civil gestión desastres | LA-604-EFB1B8FC038D LA-604-51FB51A4A299 LA-604-76700B021A9E |
| Q2233 | PE | 19 | site:gob.pe licencia construcción reglamento edificaciones | LA-604-67290469C52F LA-604-9B1D8F1F0F46 LA-604-69006A45FD81 LA-604-3849981FA1C0 LA-604-47A2D473A94B LA-604-4643FA79E724 LA-604-2934942578A9 |
| Q2234 | PE | 25 | site:gob.pe meteorología clima | – |
| Q2235 | PE | 26 | site:gob.pe seguros riesgos desastres | – |
| Q2236 | PE | 27 | site:gob.pe seguridad salud laboral | LA-604-599AEE7B17CE |
| Q2237 | PE | 28 | site:gob.pe plan continuidad operativa | LA-604-4A4AA9034C54 LA-604-F63794B031B2 LA-604-DA017980A876 LA-604-3750AD2B4C1E LA-604-DBC8064B3691 |
| Q2238 | UY | 1 | site:gub.uy prevención violencia seguridad ciudadana | LA-858-FC9799AB04D0 LA-858-4E26A51139D8 |
| Q2239 | UY | 2 | site:gub.uy resultados electorales | LA-858-60777DEF3813 |
| Q2240 | UY | 4 | site:gub.uy estadísticas delitos policía | LA-858-500ADC7C3124 |
| Q2241 | UY | 5 | site:gub.uy registro mercantil empresas | – |
| Q2242 | UY | 6 | site:gub.uy jurisprudencia sentencias judiciales | LA-858-257AB7CBCCF0 |
| Q2243 | UY | 8 | site:gub.uy protocolo diplomático relaciones exteriores | LA-858-C13AF62E9DF5 |
| Q2244 | UY | 11 | site:gub.uy transporte ferroviario ferrocarril | LA-858-C3E5EC2C2342 LA-858-358F0634E424 |
| Q2245 | UY | 12 | site:gub.uy infraestructura resiliente | LA-858-67DD7044861E LA-858-A8B3E3D710D3 LA-858-25B56CB8484E |
| Q2246 | UY | 13 | site:gub.uy monitoreo contaminación ambiental | LA-858-F412C1ABD80A LA-858-F69B76D43920 LA-858-EB4A16196205 LA-858-AB12EFB72B54 |
| Q2247 | UY | 15 | site:gub.uy protección civil gestión desastres | – |
| Q2248 | UY | 18 | site:gub.uy calidad agua potable | LA-858-089DA569CFF7 LA-858-F69B76D43920 LA-858-B9624BC852C1 |
| Q2249 | UY | 19 | site:gub.uy licencia construcción reglamento edificaciones | – |
| Q2250 | UY | 20 | site:gub.uy permiso eventos masivos seguridad | LA-858-C25964A4FFD8 LA-858-DCA3E60E7CF8 LA-858-31863AF5DEED |
| Q2251 | UY | 21 | site:gub.uy desinformación noticias falsas | LA-858-F181D50D9CD8 |
| Q2252 | UY | 22 | site:gub.uy alfabetización mediática verificación información | LA-858-0D611D82532C |
| Q2253 | UY | 23 | site:gub.uy diario oficial legislación | – |
| Q2254 | UY | 25 | site:gub.uy meteorología clima | – |
| Q2255 | UY | 26 | site:gub.uy seguros riesgos desastres | – |
| Q2256 | UY | 28 | site:gub.uy plan continuidad operativa | LA-858-813BC9895A26 LA-858-F412EA0BECB2 LA-858-24994A43C4C6 LA-858-9C8AA5ED4FA6 |
| Q2257 | UY | 29 | site:gub.uy lecciones aprendidas desastres inundaciones | – |
| Q2258 | UY | 30 | site:gub.uy estrategia inteligencia artificial | LA-858-55F2DF5E2FB1 LA-858-60799F4E26E3 LA-858-C127AB5AA527 LA-858-EFCF9740F9BB LA-858-B8FE6C0A4E1C LA-858-C395B49CF1BB LA-858-00DD7C795958 LA-858-46E0D4DED08E LA-858-2583184A7DDE LA-858-295F33F075E3 LA-858-EB0C5C43F927 LA-858-997F69120E7C LA-858-7973CD3A9548 LA-858-FA2F1F262E2C LA-858-BDA737926854 |
| Q2259 | VE | 1 | site:gob.ve prevención violencia seguridad ciudadana | – |
| Q2260 | VE | 4 | site:gob.ve estadísticas delitos policía | – |
| Q2261 | VE | 5 | site:gob.ve registro mercantil empresas | – |
| Q2262 | VE | 6 | site:gob.ve jurisprudencia sentencias judiciales | – |
| Q2263 | VE | 7 | site:gob.ve estabilidad financiera bancos | – |
| Q2264 | VE | 8 | site:gob.ve protocolo diplomático relaciones exteriores | – |
| Q2265 | VE | 10 | site:gob.ve autoridad portuaria marítima | – |
| Q2266 | VE | 11 | site:gob.ve transporte ferroviario ferrocarril | – |
| Q2267 | VE | 13 | site:gob.ve monitoreo contaminación ambiental | – |
| Q2268 | VE | 18 | site:gob.ve calidad agua potable | – |
| Q2269 | VE | 19 | site:gob.ve licencia construcción reglamento edificaciones | – |
| Q2270 | VE | 20 | site:gob.ve permiso eventos masivos seguridad | – |
| Q2271 | VE | 21 | site:gob.ve desinformación noticias falsas | – |
| Q2272 | VE | 22 | site:gob.ve alfabetización mediática verificación información | – |
| Q2273 | VE | 23 | site:gob.ve diario oficial legislación | LA-862-3456D921D07B LA-862-AC3E92410EA4 LA-862-61D30C9BE03F |
| Q2274 | VE | 24 | site:gob.ve censo población | – |
| Q2275 | VE | 25 | site:gob.ve meteorología clima | – |
| Q2276 | VE | 26 | site:gob.ve seguros riesgos desastres | – |
| Q2277 | VE | 28 | site:gob.ve plan continuidad operativa | – |
| Q2278 | ES | 1 | site:gob.es prevención violencia seguridad ciudadana | LA-724-21AB54D56627 |
| Q2279 | ES | 4 | site:gob.es estadísticas delitos policía | LA-724-A568D768FF88 |
| Q2280 | ES | 8 | site:gob.es protocolo diplomático relaciones exteriores | LA-724-7380B9433835 LA-724-29D96CBF7781 LA-724-3F03D76972B6 |
| Q2281 | ES | 11 | site:gob.es transporte ferroviario ferrocarril | – |
| Q2282 | ES | 12 | site:gob.es infraestructura resiliente | LA-724-86D6ABD859D0 |
| Q2283 | ES | 18 | site:gob.es calidad agua potable | LA-724-7FB742E3E7FD LA-724-706476ED4AF5 LA-724-AD464721ED60 |
| Q2284 | ES | 19 | site:gob.es licencia construcción reglamento edificaciones | – |
| Q2285 | ES | 20 | site:gob.es permiso eventos masivos seguridad | LA-724-495EFDCC0B6A LA-724-4B3795EA9358 |
| Q2286 | ES | 22 | site:gob.es alfabetización mediática verificación información | – |
| Q2287 | ES | 26 | site:gob.es seguros riesgos desastres | LA-724-490762C4C936 |
| Q2288 | ES | 28 | site:gob.es plan continuidad operativa | LA-724-203CB36CE84D |
| Q2289 | ES | 29 | site:gob.es lecciones aprendidas desastres inundaciones | LA-724-A74B55D76AED LA-724-21D8C6F9DB05 |
| Q2290 | MZ | 3 | site:gov.mz conflitos laborais greves | – |
| Q2291 | MZ | 4 | site:gov.mz estatísticas criminalidade polícia | – |
| Q2292 | MZ | 5 | site:gov.mz registo comercial empresas | LA-508-11F47C1F4EE1 LA-508-215B86D19D4E LA-508-FB0FAF31958A |
| Q2293 | MZ | 7 | site:gov.mz estabilidade financeira bancos | – |
| Q2294 | MZ | 8 | site:gov.mz protocolo diplomático relações exteriores | – |
| Q2295 | MZ | 10 | site:gov.mz autoridade portuária marítima | – |
| Q2296 | MZ | 11 | site:gov.mz transporte ferroviário | – |
| Q2297 | MZ | 12 | site:gov.mz infraestruturas resilientes | – |
| Q2298 | MZ | 13 | site:gov.mz monitoramento poluição ambiental | – |
| Q2299 | MZ | 19 | site:gov.mz licenciamento construção edificações | LA-508-B00FD2B754DF |
| Q2300 | MZ | 20 | site:gov.mz autorização eventos segurança pública | – |
| Q2301 | MZ | 21 | site:gov.mz desinformação notícias falsas | LA-508-080804D0C07E |
| Q2302 | MZ | 22 | site:gov.mz literacia mediática verificação fatos | – |
| Q2303 | MZ | 23 | site:gov.mz diário oficial legislação | LA-508-63B064A26714 LA-508-E71471098638 LA-508-B6EC9A128262 LA-508-98BFC5647460 LA-508-6F13C750A6B0 LA-508-7FA4F141DE89 LA-508-D4E987FE4443 |
| Q2304 | MZ | 26 | site:gov.mz seguros riscos desastres | – |
| Q2305 | MZ | 28 | site:gov.mz plano continuidade negócios | – |
| Q2306 | AO | 1 | site:gov.ao prevenção violência segurança pública | LA-024-8A09ECD8B740 LA-024-6C0952C3C127 |
| Q2307 | AO | 2 | site:gov.ao resultados eleitorais | – |
| Q2308 | AO | 3 | site:gov.ao conflitos laborais greves | – |
| Q2309 | AO | 6 | site:gov.ao jurisprudência decisões tribunais | – |
| Q2310 | AO | 8 | site:gov.ao protocolo diplomático relações exteriores | – |
| Q2311 | AO | 10 | site:gov.ao autoridade portuária marítima | – |
| Q2312 | AO | 11 | site:gov.ao transporte ferroviário | LA-024-A42E90A5D9BF |
| Q2313 | AO | 12 | site:gov.ao infraestruturas resilientes | – |
| Q2314 | AO | 13 | site:gov.ao monitoramento poluição ambiental | – |
| Q2315 | AO | 16 | site:gov.ao regulação telecomunicações | – |
| Q2316 | AO | 19 | site:gov.ao licenciamento construção edificações | LA-024-1D1830C52F08 |
| Q2317 | AO | 20 | site:gov.ao autorização eventos segurança pública | – |
| Q2318 | AO | 21 | site:gov.ao desinformação notícias falsas | LA-024-F3F0E0A76AFB LA-024-CEE150C75B1D LA-024-F702D2508556 |
| Q2319 | AO | 22 | site:gov.ao literacia mediática verificação fatos | – |
| Q2320 | AO | 23 | site:gov.ao diário oficial legislação | LA-024-C4ED323AC2D4 LA-024-74829C7916F0 LA-024-987C665D88DE |
| Q2321 | AO | 28 | site:gov.ao plano continuidade negócios | – |
| Q2322 | ST | 1 | site:gov.st prevenção violência segurança pública | – |
| Q2323 | ST | 3 | site:gov.st conflitos laborais greves | – |
| Q2324 | ST | 4 | site:gov.st estatísticas criminalidade polícia | – |
| Q2325 | ST | 7 | site:gov.st estabilidade financeira bancos | – |
| Q2326 | ST | 8 | site:gov.st protocolo diplomático relações exteriores | – |
| Q2327 | ST | 11 | site:gov.st transporte ferroviário | – |
| Q2328 | ST | 12 | site:gov.st infraestruturas resilientes | LA-678-690034EB79AB LA-678-A133E7196216 |
| Q2329 | ST | 13 | site:gov.st monitoramento poluição ambiental | – |
| Q2330 | ST | 15 | site:gov.st proteção civil desastres | – |
| Q2331 | ST | 16 | site:gov.st regulação telecomunicações | – |
| Q2332 | ST | 19 | site:gov.st licenciamento construção edificações | – |
| Q2333 | ST | 20 | site:gov.st autorização eventos segurança pública | – |
| Q2334 | ST | 21 | site:gov.st desinformação notícias falsas | – |
| Q2335 | ST | 22 | site:gov.st literacia mediática verificação fatos | – |
| Q2336 | ST | 26 | site:gov.st seguros riscos desastres | – |
| Q2337 | ST | 27 | site:gov.st segurança saúde trabalho | – |
| Q2338 | ST | 28 | site:gov.st plano continuidade negócios | – |
| Q2339 | ST | 29 | site:gov.st lições aprendidas desastres inundações | – |
| Q2340 | CV | 1 | site:gov.cv prevenção violência segurança pública | LA-132-75D8F30394D7 |
| Q2341 | CV | 3 | site:gov.cv conflitos laborais greves | – |
| Q2342 | CV | 4 | site:gov.cv estatísticas criminalidade polícia | LA-132-D375C55C0051 |
| Q2343 | CV | 5 | site:gov.cv registo comercial empresas | – |
| Q2344 | CV | 6 | site:gov.cv jurisprudência decisões tribunais | – |
| Q2345 | CV | 8 | site:gov.cv protocolo diplomático relações exteriores | – |
| Q2346 | CV | 11 | site:gov.cv transporte ferroviário | – |
| Q2347 | CV | 19 | site:gov.cv licenciamento construção edificações | – |
| Q2348 | CV | 20 | site:gov.cv autorização eventos segurança pública | – |
| Q2349 | CV | 21 | site:gov.cv desinformação notícias falsas | – |
| Q2350 | CV | 22 | site:gov.cv literacia mediática verificação fatos | – |
| Q2351 | CV | 23 | site:gov.cv diário oficial legislação | LA-132-F0D11CECE7B3 LA-132-58F661108932 |
| Q2352 | CV | 24 | site:gov.cv censo população | LA-132-959D4B2C8B55 LA-132-73BC66E0219B |
| Q2353 | CV | 26 | site:gov.cv seguros riscos desastres | – |
| Q2354 | CV | 28 | site:gov.cv plano continuidade negócios | LA-132-E1A5002D816A |
| Q2355 | GW | 3 | site:gov.gw conflitos laborais greves | – |
| Q2356 | GW | 4 | site:gov.gw estatísticas criminalidade polícia | – |
| Q2357 | GW | 5 | site:gov.gw registo comercial empresas | – |
| Q2358 | GW | 8 | site:gov.gw protocolo diplomático relações exteriores | – |
| Q2359 | GW | 10 | site:gov.gw autoridade portuária marítima | – |
| Q2360 | GW | 11 | site:gov.gw transporte ferroviário | – |
| Q2361 | GW | 12 | site:gov.gw infraestruturas resilientes | – |
| Q2362 | GW | 13 | site:gov.gw monitoramento poluição ambiental | – |
| Q2363 | GW | 15 | site:gov.gw proteção civil desastres | – |
| Q2364 | GW | 16 | site:gov.gw regulação telecomunicações | LA-624-069CD96EFBA2 |
| Q2365 | GW | 17 | site:gov.gw estatísticas comércio aduaneiro | LA-624-21EEA94D8737 |
| Q2366 | GW | 19 | site:gov.gw licenciamento construção edificações | – |
| Q2367 | GW | 20 | site:gov.gw autorização eventos segurança pública | – |
| Q2368 | GW | 22 | site:gov.gw literacia mediática verificação fatos | – |
| Q2369 | GW | 26 | site:gov.gw seguros riscos desastres | – |
| Q2370 | GW | 27 | site:gov.gw segurança saúde trabalho | – |
| Q2371 | GW | 28 | site:gov.gw plano continuidade negócios | – |
| Q2372 | GW | 29 | site:gov.gw lições aprendidas desastres inundações | – |
| Q2373 | GW | 30 | site:gov.gw estratégia inteligência artificial | – |
| Q2374 | BR | 1 | site:gov.br prevenção violência segurança pública | LA-076-0F044E08176F LA-076-E7A0B37AD1BB |
| Q2375 | BR | 4 | site:gov.br estatísticas criminalidade polícia | LA-076-8BC3C8502AEE |
| Q2376 | BR | 5 | site:gov.br registo comercial empresas | – |
| Q2377 | BR | 6 | site:gov.br jurisprudência decisões tribunais | LA-076-F09CF54D3AC0 |
| Q2378 | BR | 8 | site:gov.br protocolo diplomático relações exteriores | – |
| Q2379 | BR | 19 | site:gov.br licenciamento construção edificações | – |
| Q2380 | BR | 20 | site:gov.br autorização eventos segurança pública | LA-076-02DBEBA02904 LA-076-BD3503B3E021 LA-076-5699F596849C LA-076-A33EEA75DF94 LA-076-BFC1B027FB03 LA-076-4D47E5997D28 LA-076-9B11222CE418 LA-076-2DE4A5820AF3 |
| Q2381 | BR | 22 | site:gov.br literacia mediática verificação fatos | – |
| Q2382 | BR | 26 | site:gov.br seguros riscos desastres | – |
| Q2383 | BR | 28 | site:gov.br plano continuidade negócios | LA-076-A50E526EF18D LA-076-E3B63FF93CAF LA-076-98ED7855EDE9 LA-076-CA0882ED9F24 LA-076-56B8C44D6C5B |
| Q2384 | BR | 29 | site:gov.br lições aprendidas desastres inundações | – |
| Q2385 | TL | 2 | site:gov.tl resultados eleitorais | – |
| Q2386 | TL | 3 | site:gov.tl conflitos laborais greves | – |
| Q2387 | TL | 4 | site:gov.tl estatísticas criminalidade polícia | – |
| Q2388 | TL | 7 | site:gov.tl estabilidade financeira bancos | – |
| Q2389 | TL | 11 | site:gov.tl transporte ferroviário | – |
| Q2390 | TL | 17 | site:gov.tl estatísticas comércio aduaneiro | – |
| Q2391 | TL | 19 | site:gov.tl licenciamento construção edificações | LA-626-42D94C6DC6D8 LA-626-9BB432B31199 |
| Q2392 | TL | 20 | site:gov.tl autorização eventos segurança pública | – |
| Q2393 | TL | 21 | site:gov.tl desinformação notícias falsas | – |
| Q2394 | TL | 22 | site:gov.tl literacia mediática verificação fatos | – |
| Q2395 | TL | 23 | site:gov.tl diário oficial legislação | – |
| Q2396 | TL | 26 | site:gov.tl seguros riscos desastres | – |
| Q2397 | TL | 28 | site:gov.tl plano continuidade negócios | LA-626-84B970E98F55 |
| Q2398 | PT | 1 | site:gov.pt prevenção violência segurança pública | LA-620-2697580C9B57 LA-620-307868296789 |
| Q2399 | PT | 8 | site:gov.pt protocolo diplomático relações exteriores | – |
| Q2400 | PT | 10 | site:gov.pt autoridade portuária marítima | – |
| Q2401 | PT | 11 | site:gov.pt transporte ferroviário | – |
| Q2402 | PT | 12 | site:gov.pt infraestruturas resilientes | LA-620-7EAB412D2F41 LA-620-796B94FF9148 LA-620-B3D47491E84D |
| Q2403 | PT | 18 | site:gov.pt qualidade água potável | – |
| Q2404 | PT | 20 | site:gov.pt autorização eventos segurança pública | LA-620-52E001BE54E4 |
| Q2405 | PT | 21 | site:gov.pt desinformação notícias falsas | LA-620-6324DA9123A9 LA-620-82E53C896ACB LA-620-A63681F66D5B LA-620-5CAD64C9F153 LA-620-ADB9E4CED6A7 |
| Q2406 | PT | 22 | site:gov.pt literacia mediática verificação fatos | LA-620-DB2B49849D79 LA-620-E4821BDE0F46 LA-620-B84710DE87CA LA-620-0EC6246E37FC LA-620-82E53C896ACB LA-620-B4A9A2365074 LA-620-8083E198CB21 LA-620-B904AAC3F697 |
| Q2407 | PT | 26 | site:gov.pt seguros riscos desastres | – |
| Q2408 | PT | 27 | site:gov.pt segurança saúde trabalho | LA-620-08A939913033 LA-620-D1C075696D4D LA-620-A8FF18BED973 |
| Q2409 | PT | 28 | site:gov.pt plano continuidade negócios | – |
| Q2410 | PT | 29 | site:gov.pt lições aprendidas desastres inundações | LA-620-AA122D029091 |
| Q2411 | EG | 4 | site:gov.eg إحصائيات الجرائم الشرطة | – |
| Q2412 | EG | 6 | site:gov.eg الأحكام القضائية | LA-818-558CE8CDB44E |
| Q2413 | EG | 7 | site:gov.eg الاستقرار المالي البنوك | – |
| Q2414 | EG | 20 | site:gov.eg ترخيص الفعاليات تنظيم التجمعات | LA-818-5DEC14D712D3 |
| Q2415 | EG | 28 | site:gov.eg خطة استمرارية الأعمال | LA-818-3019D3D6368B LA-818-35DBFFAFDF90 |
| Q2416 | EG | 29 | site:gov.eg الدروس المستفادة الكوارث الفيضانات | – |
| Q2417 | LY | 3 | site:gov.ly النزاعات العمالية إضرابات | – |
| Q2418 | LY | 4 | site:gov.ly إحصائيات الجرائم الشرطة | – |
| Q2419 | LY | 6 | site:gov.ly الأحكام القضائية | LA-434-33F0A372DCA3 LA-434-C158D3E9BF1B |
| Q2420 | LY | 8 | site:gov.ly وزارة الخارجية المراسم الدبلوماسية | – |
| Q2421 | LY | 12 | site:gov.ly مرونة البنية التحتية | LA-434-00ECD67AA43E |
| Q2422 | LY | 13 | site:gov.ly رصد التلوث البيئي | LA-434-46E95744C4DA |
| Q2423 | LY | 19 | site:gov.ly رخص البناء اشتراطات | LA-434-FEE2529A4523 LA-434-8386F4B7073D LA-434-4903435D08B1 |
| Q2424 | LY | 20 | site:gov.ly ترخيص الفعاليات تنظيم التجمعات | – |
| Q2425 | LY | 22 | site:gov.ly التربية الإعلامية التحقق من الأخبار | – |
| Q2426 | LY | 26 | site:gov.ly التأمين مخاطر الكوارث | – |
| Q2427 | LY | 27 | site:gov.ly السلامة والصحة المهنية | LA-434-B3E2121021F7 LA-434-6FF9759CC942 |
| Q2428 | LY | 29 | site:gov.ly الدروس المستفادة الكوارث الفيضانات | LA-434-11961AF6E32A |
| Q2429 | SD | 1 | site:gov.sd الوقاية من العنف | – |
| Q2430 | SD | 4 | site:gov.sd إحصائيات الجرائم الشرطة | – |
| Q2431 | SD | 5 | site:gov.sd السجل التجاري الشركات | LA-729-AA5718F80583 LA-729-DE956FE92E10 LA-729-3C6D735F95B8 |
| Q2432 | SD | 8 | site:gov.sd وزارة الخارجية المراسم الدبلوماسية | – |
| Q2433 | SD | 12 | site:gov.sd مرونة البنية التحتية | – |
| Q2434 | SD | 13 | site:gov.sd رصد التلوث البيئي | – |
| Q2435 | SD | 17 | site:gov.sd إحصاءات التجارة الجمارك | – |
| Q2436 | SD | 19 | site:gov.sd رخص البناء اشتراطات | – |
| Q2437 | SD | 20 | site:gov.sd ترخيص الفعاليات تنظيم التجمعات | – |
| Q2438 | SD | 21 | site:gov.sd الأخبار الزائفة التضليل الإعلامي | – |
| Q2439 | SD | 22 | site:gov.sd التربية الإعلامية التحقق من الأخبار | – |
| Q2440 | SD | 27 | site:gov.sd السلامة والصحة المهنية | LA-729-00F3B37A98C6 |
| Q2441 | SD | 28 | site:gov.sd خطة استمرارية الأعمال | – |
| Q2442 | SD | 29 | site:gov.sd الدروس المستفادة الكوارث الفيضانات | – |
| Q2443 | SD | 30 | site:gov.sd استراتيجية الذكاء الاصطناعي | LA-729-1855309B75EF LA-729-01DDC4AE783B |
| Q2444 | EH | 1 | site:ma Western Sahara الوقاية من العنف | – |
| Q2445 | EH | 2 | site:ma Western Sahara نتائج الانتخابات | – |
| Q2446 | EH | 3 | site:ma Western Sahara النزاعات العمالية إضرابات | – |
| Q2447 | EH | 4 | site:ma Western Sahara إحصائيات الجرائم الشرطة | – |
| Q2448 | EH | 5 | site:ma Western Sahara السجل التجاري الشركات | – |
| Q2449 | EH | 6 | site:ma Western Sahara الأحكام القضائية | – |
| Q2450 | EH | 7 | site:ma Western Sahara الاستقرار المالي البنوك | – |
| Q2451 | EH | 8 | site:ma Western Sahara وزارة الخارجية المراسم الدبلوماسية | – |
| Q2452 | EH | 11 | site:ma Western Sahara النقل السكك الحديدية | – |
| Q2453 | EH | 12 | site:ma Western Sahara مرونة البنية التحتية | – |
| Q2454 | EH | 13 | site:ma Western Sahara رصد التلوث البيئي | – |
| Q2455 | EH | 14 | site:ma Western Sahara ترصد الصحة العامة | – |
| Q2456 | EH | 15 | site:ma Western Sahara الدفاع المدني الكوارث | – |
| Q2457 | EH | 16 | site:ma Western Sahara هيئة تنظيم الاتصالات | – |
| Q2458 | EH | 18 | site:ma Western Sahara جودة مياه الشرب | – |
| Q2459 | EH | 19 | site:ma Western Sahara رخص البناء اشتراطات | – |
| Q2460 | EH | 20 | site:ma Western Sahara ترخيص الفعاليات تنظيم التجمعات | – |
| Q2461 | EH | 21 | site:ma Western Sahara الأخبار الزائفة التضليل الإعلامي | – |
| Q2462 | EH | 22 | site:ma Western Sahara التربية الإعلامية التحقق من الأخبار | – |
| Q2463 | EH | 23 | site:ma Western Sahara الجريدة الرسمية القوانين | LA-732-1A8DF04A6D90 LA-732-A131F5B6E829 LA-732-B22E12F66ACE |
| Q2464 | EH | 26 | site:ma Western Sahara التأمين مخاطر الكوارث | – |
| Q2465 | EH | 27 | site:ma Western Sahara السلامة والصحة المهنية | – |
| Q2466 | EH | 28 | site:ma Western Sahara خطة استمرارية الأعمال | – |
| Q2467 | EH | 29 | site:ma Western Sahara الدروس المستفادة الكوارث الفيضانات | – |
| Q2468 | EH | 30 | site:ma Western Sahara استراتيجية الذكاء الاصطناعي | – |
| Q2469 | MR | 1 | site:gov.mr الوقاية من العنف | – |
| Q2470 | MR | 3 | site:gov.mr النزاعات العمالية إضرابات | LA-478-5A2090ACC67E LA-478-69476E22C611 LA-478-C7A023125EFD |
| Q2471 | MR | 4 | site:gov.mr إحصائيات الجرائم الشرطة | – |
| Q2472 | MR | 5 | site:gov.mr السجل التجاري الشركات | – |
| Q2473 | MR | 8 | site:gov.mr وزارة الخارجية المراسم الدبلوماسية | LA-478-83C168D3D99B |
| Q2474 | MR | 10 | site:gov.mr هيئة الموانئ البحرية | – |
| Q2475 | MR | 11 | site:gov.mr النقل السكك الحديدية | – |
| Q2476 | MR | 12 | site:gov.mr مرونة البنية التحتية | LA-478-DC7AEA77C51B LA-478-F9A68E8D62CD LA-478-56D2CB73B807 LA-478-AA5A82BF3660 |
| Q2477 | MR | 13 | site:gov.mr رصد التلوث البيئي | – |
| Q2478 | MR | 15 | site:gov.mr الدفاع المدني الكوارث | – |
| Q2479 | MR | 19 | site:gov.mr رخص البناء اشتراطات | LA-478-D7440081641E |
| Q2480 | MR | 20 | site:gov.mr ترخيص الفعاليات تنظيم التجمعات | – |
| Q2481 | MR | 21 | site:gov.mr الأخبار الزائفة التضليل الإعلامي | – |
| Q2482 | MR | 22 | site:gov.mr التربية الإعلامية التحقق من الأخبار | LA-478-AB9C5058FBEF |
| Q2483 | MR | 27 | site:gov.mr السلامة والصحة المهنية | LA-478-34EE0E5A8561 |
| Q2484 | MR | 28 | site:gov.mr خطة استمرارية الأعمال | – |
| Q2485 | MR | 29 | site:gov.mr الدروس المستفادة الكوارث الفيضانات | – |
| Q2486 | BH | 2 | site:gov.bh نتائج الانتخابات | – |
| Q2487 | BH | 3 | site:gov.bh النزاعات العمالية إضرابات | – |
| Q2488 | BH | 4 | site:gov.bh إحصائيات الجرائم الشرطة | – |
| Q2489 | BH | 5 | site:gov.bh السجل التجاري الشركات | LA-048-D5DCB6311EB3 LA-048-F2D3D0BDABDC LA-048-CDA9B6282042 |
| Q2490 | BH | 12 | site:gov.bh مرونة البنية التحتية | LA-048-FE11AAB80530 LA-048-415D02D82CD3 |
| Q2491 | BH | 13 | site:gov.bh رصد التلوث البيئي | – |
| Q2492 | BH | 15 | site:gov.bh الدفاع المدني الكوارث | LA-048-745B0D3ACFBC LA-048-326DE71265BC |
| Q2493 | BH | 20 | site:gov.bh ترخيص الفعاليات تنظيم التجمعات | – |
| Q2494 | BH | 22 | site:gov.bh التربية الإعلامية التحقق من الأخبار | – |
| Q2495 | BH | 24 | site:gov.bh تعداد السكان | – |
| Q2496 | BH | 26 | site:gov.bh التأمين مخاطر الكوارث | – |
| Q2497 | BH | 28 | site:gov.bh خطة استمرارية الأعمال | – |
| Q2498 | BH | 29 | site:gov.bh الدروس المستفادة الكوارث الفيضانات | LA-048-E3C838A75F8B |
| Q2499 | IQ | 1 | site:gov.iq الوقاية من العنف | – |
| Q2500 | IQ | 4 | site:gov.iq إحصائيات الجرائم الشرطة | – |
| Q2501 | IQ | 5 | site:gov.iq السجل التجاري الشركات | – |
| Q2502 | IQ | 6 | site:gov.iq الأحكام القضائية | – |
| Q2503 | IQ | 8 | site:gov.iq وزارة الخارجية المراسم الدبلوماسية | – |
| Q2504 | IQ | 12 | site:gov.iq مرونة البنية التحتية | – |
| Q2505 | IQ | 13 | site:gov.iq رصد التلوث البيئي | LA-368-2063B0F17377 |
| Q2506 | IQ | 15 | site:gov.iq الدفاع المدني الكوارث | LA-368-E17195A48738 LA-368-56FE0D73A3A2 LA-368-C3574882B4BF |
| Q2507 | IQ | 20 | site:gov.iq ترخيص الفعاليات تنظيم التجمعات | – |
| Q2508 | IQ | 21 | site:gov.iq الأخبار الزائفة التضليل الإعلامي | LA-368-883D35988CB4 LA-368-1CC05951DA51 |
| Q2509 | IQ | 25 | site:gov.iq الأرصاد الجوية المناخ | – |
| Q2510 | IQ | 28 | site:gov.iq خطة استمرارية الأعمال | – |
| Q2511 | IQ | 29 | site:gov.iq الدروس المستفادة الكوارث الفيضانات | – |
| Q2512 | JO | 1 | site:gov.jo الوقاية من العنف | – |
| Q2513 | JO | 2 | site:gov.jo نتائج الانتخابات | – |
| Q2514 | JO | 5 | site:gov.jo السجل التجاري الشركات | – |
| Q2515 | JO | 6 | site:gov.jo الأحكام القضائية | – |
| Q2516 | JO | 8 | site:gov.jo وزارة الخارجية المراسم الدبلوماسية | – |
| Q2517 | JO | 12 | site:gov.jo مرونة البنية التحتية | – |
| Q2518 | JO | 13 | site:gov.jo رصد التلوث البيئي | LA-400-0C1719F44462 |
| Q2519 | JO | 19 | site:gov.jo رخص البناء اشتراطات | – |
| Q2520 | JO | 20 | site:gov.jo ترخيص الفعاليات تنظيم التجمعات | – |
| Q2521 | JO | 25 | site:gov.jo الأرصاد الجوية المناخ | – |
| Q2522 | JO | 29 | site:gov.jo الدروس المستفادة الكوارث الفيضانات | – |
| Q2523 | KW | 1 | site:gov.kw الوقاية من العنف | LA-414-6C57919F43AA |
| Q2524 | KW | 4 | site:gov.kw إحصائيات الجرائم الشرطة | – |
| Q2525 | KW | 6 | site:gov.kw الأحكام القضائية | LA-414-158AAEF1E352 |
| Q2526 | KW | 8 | site:gov.kw وزارة الخارجية المراسم الدبلوماسية | LA-414-79BFBA55FE4C |
| Q2527 | KW | 10 | site:gov.kw هيئة الموانئ البحرية | – |
| Q2528 | KW | 11 | site:gov.kw النقل السكك الحديدية | – |
| Q2529 | KW | 12 | site:gov.kw مرونة البنية التحتية | – |
| Q2530 | KW | 19 | site:gov.kw رخص البناء اشتراطات | – |
| Q2531 | KW | 20 | site:gov.kw ترخيص الفعاليات تنظيم التجمعات | – |
| Q2532 | KW | 21 | site:gov.kw الأخبار الزائفة التضليل الإعلامي | – |
| Q2533 | KW | 22 | site:gov.kw التربية الإعلامية التحقق من الأخبار | – |
| Q2534 | KW | 23 | site:gov.kw الجريدة الرسمية القوانين | – |
| Q2535 | KW | 25 | site:gov.kw الأرصاد الجوية المناخ | LA-414-F02648D49E7E LA-414-C768641994FE LA-414-777C4CA89C0E LA-414-BF57B6D2E515 LA-414-B796D1300D13 LA-414-EA4E4BE13253 |
| Q2536 | KW | 29 | site:gov.kw الدروس المستفادة الكوارث الفيضانات | – |
| Q2537 | LB | 1 | site:gov.lb الوقاية من العنف | – |
| Q2538 | LB | 3 | site:gov.lb النزاعات العمالية إضرابات | – |
| Q2539 | LB | 4 | site:gov.lb إحصائيات الجرائم الشرطة | – |
| Q2540 | LB | 8 | site:gov.lb وزارة الخارجية المراسم الدبلوماسية | LA-422-419ADCD40278 |
| Q2541 | LB | 10 | site:gov.lb هيئة الموانئ البحرية | – |
| Q2542 | LB | 11 | site:gov.lb النقل السكك الحديدية | – |
| Q2543 | LB | 12 | site:gov.lb مرونة البنية التحتية | LA-422-72D9FCF6CC43 |
| Q2544 | LB | 13 | site:gov.lb رصد التلوث البيئي | – |
| Q2545 | LB | 20 | site:gov.lb ترخيص الفعاليات تنظيم التجمعات | – |
| Q2546 | LB | 21 | site:gov.lb الأخبار الزائفة التضليل الإعلامي | LA-422-A698F0B3C07B LA-422-D1342ADE93E9 LA-422-B4F531A06796 LA-422-FEE6E4BE86B7 |
| Q2547 | LB | 24 | site:gov.lb تعداد السكان | – |
| Q2548 | LB | 25 | site:gov.lb الأرصاد الجوية المناخ | LA-422-1EB787375266 |
| Q2549 | LB | 26 | site:gov.lb التأمين مخاطر الكوارث | – |
| Q2550 | LB | 29 | site:gov.lb الدروس المستفادة الكوارث الفيضانات | LA-422-CE252AEF819C LA-422-1E46BF924FAA |
| Q2551 | OM | 1 | site:gov.om الوقاية من العنف | – |
| Q2552 | OM | 2 | site:gov.om نتائج الانتخابات | – |
| Q2553 | OM | 3 | site:gov.om النزاعات العمالية إضرابات | – |
| Q2554 | OM | 5 | site:gov.om السجل التجاري الشركات | LA-512-72EAAE1E5B89 LA-512-3CBB486AA08A |
| Q2555 | OM | 6 | site:gov.om الأحكام القضائية | LA-512-5960D3E6B0CE |
| Q2556 | OM | 8 | site:gov.om وزارة الخارجية المراسم الدبلوماسية | – |
| Q2557 | OM | 11 | site:gov.om النقل السكك الحديدية | – |
| Q2558 | OM | 12 | site:gov.om مرونة البنية التحتية | – |
| Q2559 | OM | 20 | site:gov.om ترخيص الفعاليات تنظيم التجمعات | – |
| Q2560 | OM | 21 | site:gov.om الأخبار الزائفة التضليل الإعلامي | – |
| Q2561 | OM | 22 | site:gov.om التربية الإعلامية التحقق من الأخبار | – |
| Q2562 | OM | 23 | site:gov.om الجريدة الرسمية القوانين | LA-512-4ABD209BF8F3 LA-512-02875AF82E79 LA-512-4628FA5D46EA LA-512-E68A90698935 |
| Q2563 | OM | 26 | site:gov.om التأمين مخاطر الكوارث | – |
| Q2564 | OM | 28 | site:gov.om خطة استمرارية الأعمال | LA-512-851E9F9F69D4 |
| Q2565 | OM | 29 | site:gov.om الدروس المستفادة الكوارث الفيضانات | – |
| Q2566 | QA | 1 | site:gov.qa الوقاية من العنف | – |
| Q2567 | QA | 4 | site:gov.qa إحصائيات الجرائم الشرطة | – |
| Q2568 | QA | 5 | site:gov.qa السجل التجاري الشركات | – |
| Q2569 | QA | 8 | site:gov.qa وزارة الخارجية المراسم الدبلوماسية | LA-634-7BA0DAD2C7A7 |
| Q2570 | QA | 11 | site:gov.qa النقل السكك الحديدية | LA-634-D52814864913 LA-634-BEA3B00FB0DE |
| Q2571 | QA | 12 | site:gov.qa مرونة البنية التحتية | – |
| Q2572 | QA | 13 | site:gov.qa رصد التلوث البيئي | – |
| Q2573 | QA | 15 | site:gov.qa الدفاع المدني الكوارث | – |
| Q2574 | QA | 18 | site:gov.qa جودة مياه الشرب | – |
| Q2575 | QA | 20 | site:gov.qa ترخيص الفعاليات تنظيم التجمعات | LA-634-7CC30F07270E LA-634-1AA97343B3AB LA-634-F54BBB30E33A LA-634-3916281CADC6 |
| Q2576 | QA | 21 | site:gov.qa الأخبار الزائفة التضليل الإعلامي | – |
| Q2577 | QA | 24 | site:gov.qa تعداد السكان | – |
| Q2578 | QA | 26 | site:gov.qa التأمين مخاطر الكوارث | – |
| Q2579 | QA | 29 | site:gov.qa الدروس المستفادة الكوارث الفيضانات | LA-634-A97F52FCC494 CT-634-352EAE5AC6 LA-634-102EEF25157F |
| Q2580 | SA | 1 | site:gov.sa الوقاية من العنف | LA-682-6DF216C4E8CF LA-682-AD13C5DB75C9 |
| Q2581 | SA | 4 | site:gov.sa إحصائيات الجرائم الشرطة | – |
| Q2582 | SA | 8 | site:gov.sa وزارة الخارجية المراسم الدبلوماسية | – |
| Q2583 | SA | 12 | site:gov.sa مرونة البنية التحتية | LA-682-DB53E70975DD LA-682-D78F80166885 |
| Q2584 | SA | 18 | site:gov.sa جودة مياه الشرب | LA-682-B26F640A34F1 |
| Q2585 | SA | 20 | site:gov.sa ترخيص الفعاليات تنظيم التجمعات | – |
| Q2586 | SA | 22 | site:gov.sa التربية الإعلامية التحقق من الأخبار | – |
| Q2587 | SA | 26 | site:gov.sa التأمين مخاطر الكوارث | LA-682-9F278FA62F21 |
| Q2588 | SA | 29 | site:gov.sa الدروس المستفادة الكوارث الفيضانات | – |
| Q2589 | PS | 1 | site:gov.ps الوقاية من العنف | – |
| Q2590 | PS | 3 | site:gov.ps النزاعات العمالية إضرابات | – |
| Q2591 | PS | 4 | site:gov.ps إحصائيات الجرائم الشرطة | – |
| Q2592 | PS | 5 | site:gov.ps السجل التجاري الشركات | – |
| Q2593 | PS | 8 | site:gov.ps وزارة الخارجية المراسم الدبلوماسية | – |
| Q2594 | PS | 11 | site:gov.ps النقل السكك الحديدية | – |
| Q2595 | PS | 12 | site:gov.ps مرونة البنية التحتية | LA-275-15F07A5825DC LA-275-DBFD7BAAC634 |
| Q2596 | PS | 13 | site:gov.ps رصد التلوث البيئي | – |
| Q2597 | PS | 19 | site:gov.ps رخص البناء اشتراطات | – |
| Q2598 | PS | 20 | site:gov.ps ترخيص الفعاليات تنظيم التجمعات | – |
| Q2599 | PS | 23 | site:gov.ps الجريدة الرسمية القوانين | LA-275-07DAF49BB10B LA-275-C5563E24FC5C |
| Q2600 | PS | 26 | site:gov.ps التأمين مخاطر الكوارث | – |
| Q2601 | PS | 28 | site:gov.ps خطة استمرارية الأعمال | – |
| Q2602 | SY | 2 | site:gov.sy نتائج الانتخابات | LA-760-47C0C4B2E839 |
| Q2603 | SY | 3 | site:gov.sy النزاعات العمالية إضرابات | – |
| Q2604 | SY | 4 | site:gov.sy إحصائيات الجرائم الشرطة | – |
| Q2605 | SY | 5 | site:gov.sy السجل التجاري الشركات | – |
| Q2606 | SY | 7 | site:gov.sy الاستقرار المالي البنوك | LA-760-B30A049082AB |
| Q2607 | SY | 8 | site:gov.sy وزارة الخارجية المراسم الدبلوماسية | – |
| Q2608 | SY | 10 | site:gov.sy هيئة الموانئ البحرية | – |
| Q2609 | SY | 12 | site:gov.sy مرونة البنية التحتية | LA-760-F78113211B7C LA-760-8D68BA6541F6 |
| Q2610 | SY | 13 | site:gov.sy رصد التلوث البيئي | – |
| Q2611 | SY | 16 | site:gov.sy هيئة تنظيم الاتصالات | LA-760-C6042DDF6653 |
| Q2612 | SY | 19 | site:gov.sy رخص البناء اشتراطات | – |
| Q2613 | SY | 20 | site:gov.sy ترخيص الفعاليات تنظيم التجمعات | LA-760-C6042DDF6653 |
| Q2614 | SY | 21 | site:gov.sy الأخبار الزائفة التضليل الإعلامي | – |
| Q2615 | SY | 22 | site:gov.sy التربية الإعلامية التحقق من الأخبار | – |
| Q2616 | SY | 23 | site:gov.sy الجريدة الرسمية القوانين | – |
| Q2617 | SY | 24 | site:gov.sy تعداد السكان | – |
| Q2618 | SY | 25 | site:gov.sy الأرصاد الجوية المناخ | – |
| Q2619 | SY | 26 | site:gov.sy التأمين مخاطر الكوارث | – |
| Q2620 | SY | 28 | site:gov.sy خطة استمرارية الأعمال | – |
| Q2621 | AE | 1 | site:gov.ae الوقاية من العنف | LA-784-0301B549F03E |
| Q2622 | AE | 2 | site:gov.ae نتائج الانتخابات | LA-784-9D90478E87EF |
| Q2623 | AE | 3 | site:gov.ae النزاعات العمالية إضرابات | LA-784-D3065D9E4D2A LA-784-747B22062D75 LA-784-6446413F6266 |
| Q2624 | AE | 4 | site:gov.ae إحصائيات الجرائم الشرطة | – |
| Q2625 | AE | 5 | site:gov.ae السجل التجاري الشركات | LA-784-B9AC3BB4F167 |
| Q2626 | AE | 7 | site:gov.ae الاستقرار المالي البنوك | – |
| Q2627 | AE | 8 | site:gov.ae وزارة الخارجية المراسم الدبلوماسية | LA-784-8D4E9F753F52 LA-784-948079EA1FE7 |
| Q2628 | AE | 10 | site:gov.ae هيئة الموانئ البحرية | – |
| Q2629 | AE | 11 | site:gov.ae النقل السكك الحديدية | – |
| Q2630 | AE | 12 | site:gov.ae مرونة البنية التحتية | – |
| Q2631 | AE | 19 | site:gov.ae رخص البناء اشتراطات | – |
| Q2632 | AE | 20 | site:gov.ae ترخيص الفعاليات تنظيم التجمعات | LA-784-D17CC709DADD LA-784-0BDCAC53EF1F LA-784-A173477B8DCD LA-784-925258D37520 |
| Q2633 | AE | 21 | site:gov.ae الأخبار الزائفة التضليل الإعلامي | LA-784-F2317B671A79 LA-784-4CFC7DCFE7B5 |
| Q2634 | AE | 22 | site:gov.ae التربية الإعلامية التحقق من الأخبار | – |
| Q2635 | AE | 25 | site:gov.ae الأرصاد الجوية المناخ | – |
| Q2636 | AE | 26 | site:gov.ae التأمين مخاطر الكوارث | – |
| Q2637 | AE | 29 | site:gov.ae الدروس المستفادة الكوارث الفيضانات | LA-784-594FC3A6B6D7 LA-784-94D31A73164F |
| Q2638 | YE | 1 | site:gov.ye الوقاية من العنف | – |
| Q2639 | YE | 2 | site:gov.ye نتائج الانتخابات | – |
| Q2640 | YE | 3 | site:gov.ye النزاعات العمالية إضرابات | LA-887-CCE70C5D1A60 |
| Q2641 | YE | 4 | site:gov.ye إحصائيات الجرائم الشرطة | – |
| Q2642 | YE | 8 | site:gov.ye وزارة الخارجية المراسم الدبلوماسية | – |
| Q2643 | YE | 10 | site:gov.ye هيئة الموانئ البحرية | – |
| Q2644 | YE | 11 | site:gov.ye النقل السكك الحديدية | – |
| Q2645 | YE | 12 | site:gov.ye مرونة البنية التحتية | LA-887-09704B2035E0 |
| Q2646 | YE | 13 | site:gov.ye رصد التلوث البيئي | – |
| Q2647 | YE | 16 | site:gov.ye هيئة تنظيم الاتصالات | – |
| Q2648 | YE | 19 | site:gov.ye رخص البناء اشتراطات | – |
| Q2649 | YE | 20 | site:gov.ye ترخيص الفعاليات تنظيم التجمعات | – |
| Q2650 | YE | 21 | site:gov.ye الأخبار الزائفة التضليل الإعلامي | – |
| Q2651 | YE | 26 | site:gov.ye التأمين مخاطر الكوارث | – |
| Q2652 | YE | 28 | site:gov.ye خطة استمرارية الأعمال | – |
| Q2653 | YE | 29 | site:gov.ye الدروس المستفادة الكوارث الفيضانات | – |
| Q2654 | NL | 4 | site:rijksoverheid.nl criminaliteitscijfers | – |
| Q2655 | NL | 6 | site:rijksoverheid.nl rechtspraak | LA-528-39BB1629A731 |
| Q2656 | NL | 7 | site:rijksoverheid.nl financiële stabiliteit | LA-528-D49B571AA524 |
| Q2657 | NL | 8 | site:rijksoverheid.nl diplomatiek protocol | – |
| Q2658 | NL | 12 | site:rijksoverheid.nl infrastructuur weerbaarheid | LA-528-BA62435D3327 LA-528-2DF6A4435424 LA-528-D7795D9BA210 LA-528-113588BC2C96 |
| Q2659 | NL | 15 | site:rijksoverheid.nl rampenbestrijding | – |
| Q2660 | NL | 16 | site:rijksoverheid.nl telecommunicatie | – |
| Q2661 | NL | 19 | site:rijksoverheid.nl bouwvergunning | LA-528-FAA8958D5BEA |
| Q2662 | NL | 20 | site:rijksoverheid.nl evenementenvergunning | LA-528-4FAD36253ADA LA-528-90224848AB34 LA-528-CA777CA6E95D |
| Q2663 | NL | 22 | site:rijksoverheid.nl mediawijsheid | LA-528-4E0EAE89265C LA-528-363007420FC0 |
| Q2664 | NL | 24 | site:rijksoverheid.nl volkstelling | – |
| Q2665 | NL | 25 | site:rijksoverheid.nl klimaat | – |
| Q2666 | NL | 26 | site:rijksoverheid.nl rampenverzekering | – |
| Q2667 | NL | 28 | site:rijksoverheid.nl bedrijfscontinuïteit | – |
| Q2668 | NL | 29 | site:rijksoverheid.nl evaluatie ramp | – |
| Q2669 | AW | 1 | site:gobierno.aw geweldpreventie | – |
| Q2670 | AW | 2 | site:gobierno.aw verkiezingsuitslagen | LA-533-37475A5E1F9B LA-533-915CAD7FD87B LA-533-B7EF51B1AACC |
| Q2671 | AW | 3 | site:gobierno.aw arbeidsconflicten | – |
| Q2672 | AW | 4 | site:gobierno.aw criminaliteitscijfers | – |
| Q2673 | AW | 5 | site:gobierno.aw handelsregister | – |
| Q2674 | AW | 6 | site:gobierno.aw rechtspraak | – |
| Q2675 | AW | 7 | site:gobierno.aw financiële stabiliteit | LA-533-4D899FCAAC23 |
| Q2676 | AW | 8 | site:gobierno.aw diplomatiek protocol | – |
| Q2677 | AW | 11 | site:gobierno.aw spoorwegen | – |
| Q2678 | AW | 12 | site:gobierno.aw infrastructuur weerbaarheid | LA-533-193E2D30653A |
| Q2679 | AW | 13 | site:gobierno.aw milieuvervuiling | – |
| Q2680 | AW | 15 | site:gobierno.aw rampenbestrijding | LA-533-B230FDB53A56 LA-533-6722E852EB1B |
| Q2681 | AW | 16 | site:gobierno.aw telecommunicatie | LA-533-B4B84C908D0B |
| Q2682 | AW | 18 | site:gobierno.aw drinkwater | – |
| Q2683 | AW | 19 | site:gobierno.aw bouwvergunning | LA-533-4763FDFA563E LA-533-D73666AC7EC2 LA-533-8F1227A3C7C1 |
| Q2684 | AW | 20 | site:gobierno.aw evenementenvergunning | – |
| Q2685 | AW | 21 | site:gobierno.aw desinformatie | – |
| Q2686 | AW | 22 | site:gobierno.aw mediawijsheid | – |
| Q2687 | AW | 23 | site:gobierno.aw wetgeving | LA-533-1D0B214F21E1 LA-533-003063E08AF0 LA-533-9426ABE0117C LA-533-21F76A218A7B |
| Q2688 | AW | 24 | site:gobierno.aw volkstelling | – |
| Q2689 | AW | 26 | site:gobierno.aw rampenverzekering | – |
| Q2690 | AW | 27 | site:gobierno.aw arbeidsveiligheid | – |
| Q2691 | AW | 28 | site:gobierno.aw bedrijfscontinuïteit | – |
| Q2692 | AW | 29 | site:gobierno.aw evaluatie ramp | LA-533-D6AB4C158B3C |
| Q2693 | AW | 30 | site:gobierno.aw kunstmatige intelligentie | LA-533-66A71CB5D0DA |
| Q2694 | BQ | 1 | site:rijksdienstcn.com Bonaire geweldpreventie | LA-535-43C4D8C9D8B8 |
| Q2695 | BQ | 2 | site:rijksdienstcn.com Bonaire verkiezingsuitslagen | – |
| Q2696 | BQ | 3 | site:rijksdienstcn.com Bonaire arbeidsconflicten | – |
| Q2697 | BQ | 4 | site:rijksdienstcn.com Bonaire criminaliteitscijfers | – |
| Q2698 | BQ | 5 | site:rijksdienstcn.com Bonaire handelsregister | – |
| Q2699 | BQ | 6 | site:rijksdienstcn.com Bonaire rechtspraak | – |
| Q2700 | BQ | 7 | site:rijksdienstcn.com Bonaire financiële stabiliteit | – |
| Q2701 | BQ | 8 | site:rijksdienstcn.com Bonaire diplomatiek protocol | – |
| Q2702 | BQ | 11 | site:rijksdienstcn.com Bonaire spoorwegen | – |
| Q2703 | BQ | 12 | site:rijksdienstcn.com Bonaire infrastructuur weerbaarheid | LA-535-5815A585E5CF |
| Q2704 | BQ | 13 | site:rijksdienstcn.com Bonaire milieuvervuiling | – |
| Q2705 | BQ | 15 | site:rijksdienstcn.com Bonaire rampenbestrijding | – |
| Q2706 | BQ | 16 | site:rijksdienstcn.com Bonaire telecommunicatie | LA-535-1D769D0A0414 LA-535-920A1CC2E8D4 LA-535-0D6135E7CDAF |
| Q2707 | BQ | 17 | site:rijksdienstcn.com Bonaire handelsstatistieken | – |
| Q2708 | BQ | 19 | site:rijksdienstcn.com Bonaire bouwvergunning | – |
| Q2709 | BQ | 20 | site:rijksdienstcn.com Bonaire evenementenvergunning | – |
| Q2710 | BQ | 21 | site:rijksdienstcn.com Bonaire desinformatie | – |
| Q2711 | BQ | 22 | site:rijksdienstcn.com Bonaire mediawijsheid | – |
| Q2712 | BQ | 23 | site:rijksdienstcn.com Bonaire wetgeving | LA-535-FAA615015E0A |
| Q2713 | BQ | 24 | site:rijksdienstcn.com Bonaire volkstelling | – |
| Q2714 | BQ | 25 | site:rijksdienstcn.com Bonaire klimaat | LA-535-72F3B837F61B LA-535-59CE8D488B8C |
| Q2715 | BQ | 26 | site:rijksdienstcn.com Bonaire rampenverzekering | – |
| Q2716 | BQ | 27 | site:rijksdienstcn.com Bonaire arbeidsveiligheid | – |
| Q2717 | BQ | 28 | site:rijksdienstcn.com Bonaire bedrijfscontinuïteit | – |
| Q2718 | BQ | 30 | site:rijksdienstcn.com Bonaire kunstmatige intelligentie | – |
| Q2719 | CW | 1 | site:gobiernu.cw geweldpreventie | – |
| Q2720 | CW | 3 | site:gobiernu.cw arbeidsconflicten | – |
| Q2721 | CW | 4 | site:gobiernu.cw criminaliteitscijfers | – |
| Q2722 | CW | 5 | site:gobiernu.cw handelsregister | LA-531-918D32CD56DE |
| Q2723 | CW | 6 | site:gobiernu.cw rechtspraak | – |
| Q2724 | CW | 8 | site:gobiernu.cw diplomatiek protocol | – |
| Q2725 | CW | 11 | site:gobiernu.cw spoorwegen | – |
| Q2726 | CW | 12 | site:gobiernu.cw infrastructuur weerbaarheid | – |
| Q2727 | CW | 13 | site:gobiernu.cw milieuvervuiling | – |
| Q2728 | CW | 14 | site:gobiernu.cw volksgezondheid | LA-531-A8F6632F81AB LA-531-3C924CACCD98 LA-531-F1A041DB2D1E LA-531-1C556DB4BDED |
| Q2729 | CW | 15 | site:gobiernu.cw rampenbestrijding | LA-531-29B7D0CB8C1B |
| Q2730 | CW | 16 | site:gobiernu.cw telecommunicatie | – |
| Q2731 | CW | 18 | site:gobiernu.cw drinkwater | – |
| Q2732 | CW | 19 | site:gobiernu.cw bouwvergunning | – |
| Q2733 | CW | 20 | site:gobiernu.cw evenementenvergunning | LA-531-FD927A5A3D77 |
| Q2734 | CW | 21 | site:gobiernu.cw desinformatie | – |
| Q2735 | CW | 22 | site:gobiernu.cw mediawijsheid | – |
| Q2736 | CW | 23 | site:gobiernu.cw wetgeving | LA-531-487CAF09D69C LA-531-FAED4E6E9229 |
| Q2737 | CW | 24 | site:gobiernu.cw volkstelling | – |
| Q2738 | CW | 26 | site:gobiernu.cw rampenverzekering | – |
| Q2739 | CW | 27 | site:gobiernu.cw arbeidsveiligheid | – |
| Q2740 | SR | 1 | site:gov.sr geweldpreventie | – |
| Q2741 | SR | 4 | site:gov.sr criminaliteitscijfers | – |
| Q2742 | SR | 5 | site:gov.sr handelsregister | – |
| Q2743 | SR | 6 | site:gov.sr rechtspraak | LA-740-FC99D06C0A9B LA-740-4F88E2CDD315 |
| Q2744 | SR | 7 | site:gov.sr financiële stabiliteit | LA-740-6F066E3E0F9D LA-740-800D9A9DC3C9 LA-740-9D717BEFF5A2 |
| Q2745 | SR | 8 | site:gov.sr diplomatiek protocol | – |
| Q2746 | SR | 10 | site:gov.sr havenautoriteit | – |
| Q2747 | SR | 11 | site:gov.sr spoorwegen | – |
| Q2748 | SR | 13 | site:gov.sr milieuvervuiling | – |
| Q2749 | SR | 15 | site:gov.sr rampenbestrijding | – |
| Q2750 | SR | 19 | site:gov.sr bouwvergunning | LA-740-800DDF40F298 LA-740-05A29C71BB1C LA-740-21C4271C1028 |
| Q2751 | SR | 20 | site:gov.sr evenementenvergunning | – |
| Q2752 | SR | 21 | site:gov.sr desinformatie | – |
| Q2753 | SR | 22 | site:gov.sr mediawijsheid | LA-740-F0BA23697F33 |
| Q2754 | SR | 23 | site:gov.sr wetgeving | LA-740-ACFF64E0CBE6 LA-740-0D658856AC8A LA-740-52F8EAD7FA74 |
| Q2755 | SR | 28 | site:gov.sr bedrijfscontinuïteit | – |
| Q2756 | AT | 1 | site:gv.at Gewaltprävention | LA-040-0FBB141880D0 LA-040-6BBD8FEC90A5 LA-040-11D1EBC3C21D LA-040-EDF9D27EBAC1 LA-040-EF1E8AB7E916 LA-040-82753CEF2E62 LA-040-2F8247246488 LA-040-42F77C40FBBF |
| Q2757 | AT | 3 | site:gv.at Arbeitskämpfe | – |
| Q2758 | AT | 4 | site:gv.at Kriminalstatistik | LA-040-3B8A5D49B55C LA-040-A8CAACB50C81 |
| Q2759 | AT | 7 | site:gv.at Finanzstabilität | – |
| Q2760 | AT | 10 | site:gv.at Hafenbehörde | – |
| Q2761 | AT | 12 | site:gv.at Infrastruktur Resilienz | LA-040-1983C45CB44D LA-040-942D4EA9CA6E LA-040-8B183D71FFD3 LA-040-22092549BD33 LA-040-1BC53824DD77 |
| Q2762 | AT | 19 | site:gv.at Baugenehmigung | – |
| Q2763 | AT | 21 | site:gv.at Desinformation | LA-040-977D5E65021C LA-040-D370499C6A2C LA-040-C57E678E3904 LA-040-9EC85135E873 LA-040-DF55A1DD8040 |
| Q2764 | AT | 22 | site:gv.at Medienkompetenz | LA-040-5C5F6091F94F LA-040-A82A85155A6D LA-040-5F39E37D256E LA-040-9E6367A8699D LA-040-9CAE033C371D |
| Q2765 | AT | 26 | site:gv.at Elementarversicherung | – |
| Q2766 | AT | 29 | site:gv.at Katastrophen Auswertung | – |
| Q2767 | DE | 1 | site:bund.de Gewaltprävention | LA-276-E861C9D90CC7 LA-276-E5D27C55B615 |
| Q2768 | DE | 2 | site:bund.de Wahlergebnisse | – |
| Q2769 | DE | 4 | site:bund.de Kriminalstatistik | – |
| Q2770 | DE | 5 | site:bund.de Handelsregister | LA-276-E26FF0F92761 LA-276-84A48AFF485F |
| Q2771 | DE | 8 | site:bund.de diplomatisches Protokoll | – |
| Q2772 | DE | 11 | site:bund.de Eisenbahn | – |
| Q2773 | DE | 12 | site:bund.de Infrastruktur Resilienz | LA-276-08B0F5DA0F29 LA-276-77FC74EC45D7 |
| Q2774 | DE | 15 | site:bund.de Katastrophenschutz | LA-276-F8CCD24A8073 |
| Q2775 | DE | 16 | site:bund.de Telekommunikation | LA-276-BCACB496888E |
| Q2776 | DE | 19 | site:bund.de Baugenehmigung | LA-276-8CBF94D96660 LA-276-C5363C53B2BD LA-276-32466506FC11 |
| Q2777 | DE | 20 | site:bund.de Veranstaltungssicherheit | LA-276-CF65196BA154 LA-276-47604FE68A08 LA-276-FFECB166104F LA-276-484B653E70AC LA-276-3F460B949B0F LA-276-EEF2079F7B73 LA-276-EA52AED49396 LA-276-50A32F801B4C LA-276-232E4B17A3EE LA-276-FCB0B2ECA892 LA-276-AC842B05B9DF |
| Q2778 | DE | 22 | site:bund.de Medienkompetenz | LA-276-E8B43A99A180 LA-276-E82C351A76FF LA-276-7A052137216A LA-276-93A4DFCD4B43 LA-276-AD5D2847416F LA-276-3F28051AE43C LA-276-6B9A5DEEC45E LA-276-D5C60D783D48 LA-276-015298618DE0 LA-276-8ADA8CB6B8E6 |
| Q2779 | DE | 25 | site:bund.de Wetterdienst | – |
| Q2780 | DE | 26 | site:bund.de Elementarversicherung | – |
| Q2781 | DE | 28 | site:bund.de Notfallplanung | – |
| Q2782 | LI | 3 | site:llv.li Arbeitskämpfe | – |
| Q2783 | LI | 4 | site:llv.li Kriminalstatistik | – |
| Q2784 | LI | 5 | site:llv.li Handelsregister | LA-438-F04880A5D63A LA-438-8D26A5513C86 LA-438-47796E18AA2E |
| Q2785 | LI | 6 | site:llv.li Rechtsprechung | LA-438-CE5D83866ACC LA-438-3B080F65AA34 |
| Q2786 | LI | 7 | site:llv.li Finanzstabilität | LA-438-A6FAC024E401 |
| Q2787 | LI | 11 | site:llv.li Eisenbahn | – |
| Q2788 | LI | 12 | site:llv.li Infrastruktur Resilienz | LA-438-E42E748BBC48 |
| Q2789 | LI | 13 | site:llv.li Umweltüberwachung | – |
| Q2790 | LI | 16 | site:llv.li Telekommunikation | – |
| Q2791 | LI | 17 | site:llv.li Außenhandel | – |
| Q2792 | LI | 18 | site:llv.li Trinkwasser | LA-438-544C5E0EBB4D |
| Q2793 | LI | 19 | site:llv.li Baugenehmigung | – |
| Q2794 | LI | 20 | site:llv.li Veranstaltungssicherheit | – |
| Q2795 | LI | 21 | site:llv.li Desinformation | LA-438-9BF5242E817F |
| Q2796 | LI | 22 | site:llv.li Medienkompetenz | LA-438-955E03F48EE9 |
| Q2797 | LI | 23 | site:llv.li Gesetzblatt | LA-438-6BC7E6EE6049 |
| Q2798 | LI | 24 | site:llv.li Volkszählung | LA-438-777B6F6D7BC0 LA-438-1E47DB17A4A3 LA-438-989799BFB634 LA-438-ECA89B28141F |
| Q2799 | LI | 26 | site:llv.li Elementarversicherung | – |
| Q2800 | LI | 28 | site:llv.li Notfallplanung | LA-438-F2112484E060 |
| Q2801 | CH | 1 | site:admin.ch Gewaltprävention | LA-756-97C8744F25EC |
| Q2802 | CH | 2 | site:admin.ch Wahlergebnisse | – |
| Q2803 | CH | 6 | site:admin.ch Rechtsprechung | LA-756-7438564A36FC |
| Q2804 | CH | 8 | site:admin.ch diplomatisches Protokoll | LA-756-2EE304924680 |
| Q2805 | CH | 10 | site:admin.ch Hafenbehörde | – |
| Q2806 | CH | 12 | site:admin.ch Infrastruktur Resilienz | LA-756-ECC38904788D LA-756-F163579A8381 LA-756-6F9A19B8C6C2 LA-756-BEF0D8D98887 |
| Q2807 | CH | 19 | site:admin.ch Baugenehmigung | – |
| Q2808 | CH | 20 | site:admin.ch Veranstaltungssicherheit | LA-756-6BFA5DE77684 LA-756-F4BDD4929A03 LA-756-C6652D9918F4 LA-756-A69D17ABE780 LA-756-82D1F19475B0 LA-756-E1516C02D29B LA-756-B4BA98985C39 LA-756-5A1DD47A8F17 LA-756-F54958E99DAE LA-756-F38CED9EE136 LA-756-E43DB0C3BE90 LA-756-B36B697EF14A LA-756-40F22AAB4335 LA-756-7988961CAD16 |
| Q2809 | CH | 22 | site:admin.ch Medienkompetenz | LA-756-B682DC9A5B62 LA-756-8E3510F9C59C LA-756-ECAE9BD0829C LA-756-E22D57379D86 LA-756-8D8406E650F3 |
| Q2810 | CH | 23 | site:admin.ch Gesetzblatt | – |
| Q2811 | CH | 25 | site:admin.ch Wetterdienst | – |
| Q2812 | CH | 26 | site:admin.ch Elementarversicherung | – |
| Q2813 | CH | 29 | site:admin.ch Katastrophen Auswertung | LA-756-4EED65C0121F LA-756-19771B6A20EF |
| Q2814 | KZ | 1 | site:gov.kz профилактика насилия | LA-398-5DC43D3A53E0 LA-398-9383018C761C |
| Q2815 | KZ | 3 | site:gov.kz трудовые споры | – |
| Q2816 | KZ | 4 | site:gov.kz преступность | LA-398-07C5B9CC6C24 |
| Q2817 | KZ | 5 | site:gov.kz реестр предприятий | LA-398-D2759F993A10 |
| Q2818 | KZ | 6 | site:gov.kz судебная практика | – |
| Q2819 | KZ | 8 | site:gov.kz дипломатический протокол | LA-398-02F13D1DABC9 LA-398-101A820F70BF |
| Q2820 | KZ | 11 | site:gov.kz железнодорожный транспорт | LA-398-57E58CF675DF LA-398-CD5E45B479BC LA-398-A5F973D386A8 LA-398-BD327B834FDB |
| Q2821 | KZ | 18 | site:gov.kz питьевая вода | LA-398-15CDF1452FF1 |
| Q2822 | KZ | 19 | site:gov.kz разрешение строительство | LA-398-A1123694152B LA-398-577FC615CBFA LA-398-60A4FE70E354 |
| Q2823 | KZ | 20 | site:gov.kz массовые мероприятия | – |
| Q2824 | KZ | 21 | site:gov.kz дезинформация | – |
| Q2825 | KZ | 23 | site:gov.kz законодательство | LA-398-A24F9086AF3D LA-398-2CF78295ACD8 LA-398-A1123694152B LA-398-D47F14537F69 LA-398-4E1FBACCD008 LA-398-38F83072DD73 |
| Q2826 | KZ | 28 | site:gov.kz непрерывность деятельности | – |
| Q2827 | KG | 1 | site:gov.kg профилактика насилия | LA-417-07429CF28771 LA-417-F07B362939BC LA-417-DD2156F1665F LA-417-D8A94B0410F5 |
| Q2828 | KG | 3 | site:gov.kg трудовые споры | LA-417-2C89E402DE29 |
| Q2829 | KG | 5 | site:gov.kg реестр предприятий | – |
| Q2830 | KG | 7 | site:gov.kg финансовая стабильность | – |
| Q2831 | KG | 8 | site:gov.kg дипломатический протокол | – |
| Q2832 | KG | 11 | site:gov.kg железнодорожный транспорт | LA-417-1E1823D41FDC LA-417-7B53CD6E74F5 LA-417-CA8D6896334D |
| Q2833 | KG | 12 | site:gov.kg устойчивость инфраструктуры | – |
| Q2834 | KG | 13 | site:gov.kg экологический мониторинг | – |
| Q2835 | KG | 17 | site:gov.kg внешняя торговля | LA-417-D1B9F4BF29AA |
| Q2836 | KG | 19 | site:gov.kg разрешение строительство | LA-417-1E9FB70FE04B LA-417-01CF3B7EC748 |
| Q2837 | KG | 20 | site:gov.kg массовые мероприятия | – |
| Q2838 | KG | 21 | site:gov.kg дезинформация | – |
| Q2839 | KG | 23 | site:gov.kg законодательство | LA-417-DD2027A259D1 LA-417-73B08FFE285D LA-417-248A15D54089 LA-417-C00E7EA8EC0C LA-417-14F257314679 |
| Q2840 | KG | 24 | site:gov.kg перепись населения | LA-417-7147129B947E LA-417-837F18B2B899 |
| Q2841 | KG | 26 | site:gov.kg страхование рисков | – |
| Q2842 | KG | 27 | site:gov.kg охрана труда | – |
| Q2843 | KG | 28 | site:gov.kg непрерывность деятельности | – |
| Q2844 | KG | 29 | site:gov.kg последствия наводнения | – |
| Q2845 | KG | 30 | site:gov.kg искусственный интеллект | – |
| Q2846 | TJ | 1 | site:gov.tj профилактика насилия | – |
| Q2847 | TJ | 3 | site:gov.tj трудовые споры | – |
| Q2848 | TJ | 4 | site:gov.tj преступность | – |
| Q2849 | TJ | 5 | site:gov.tj реестр предприятий | – |
| Q2850 | TJ | 11 | site:gov.tj железнодорожный транспорт | – |
| Q2851 | TJ | 12 | site:gov.tj устойчивость инфраструктуры | LA-762-71190A69E169 |
| Q2852 | TJ | 19 | site:gov.tj разрешение строительство | – |
| Q2853 | TJ | 20 | site:gov.tj массовые мероприятия | – |
| Q2854 | TJ | 21 | site:gov.tj дезинформация | – |
| Q2855 | TJ | 23 | site:gov.tj законодательство | – |
| Q2856 | TJ | 28 | site:gov.tj непрерывность деятельности | – |
| Q2857 | TJ | 30 | site:gov.tj искусственный интеллект | – |
| Q2858 | TM | 1 | site:gov.tm профилактика насилия | – |
| Q2859 | TM | 3 | site:gov.tm трудовые споры | – |
| Q2860 | TM | 4 | site:gov.tm преступность | – |
| Q2861 | TM | 5 | site:gov.tm реестр предприятий | – |
| Q2862 | TM | 12 | site:gov.tm устойчивость инфраструктуры | – |
| Q2863 | TM | 13 | site:gov.tm экологический мониторинг | LA-795-1C729AE676F2 |
| Q2864 | TM | 19 | site:gov.tm разрешение строительство | LA-795-7A37070626D5 |
| Q2865 | TM | 20 | site:gov.tm массовые мероприятия | LA-795-2A85B9ED8E82 LA-795-07EF3E144854 |
| Q2866 | TM | 21 | site:gov.tm дезинформация | – |
| Q2867 | TM | 27 | site:gov.tm охрана труда | LA-795-6EFC104C47C0 LA-795-959F8B514472 |
| Q2868 | UZ | 1 | site:gov.uz профилактика насилия | – |
| Q2869 | UZ | 3 | site:gov.uz трудовые споры | LA-860-456AC68659D4 LA-860-001DB45A2258 |
| Q2870 | UZ | 5 | site:gov.uz реестр предприятий | LA-860-36479ECAE909 |
| Q2871 | UZ | 7 | site:gov.uz финансовая стабильность | – |
| Q2872 | UZ | 10 | site:gov.uz морской порт | – |
| Q2873 | UZ | 11 | site:gov.uz железнодорожный транспорт | LA-860-B3BBA3593C90 LA-860-DA1EDF7F4CB7 LA-860-6C2094A6AE91 LA-860-4F23174B8489 |
| Q2874 | UZ | 15 | site:gov.uz чрезвычайные ситуации | LA-860-84068522532C |
| Q2875 | UZ | 16 | site:gov.uz связь | LA-860-6DDB70DC825B |
| Q2876 | UZ | 19 | site:gov.uz разрешение строительство | LA-860-E6D08060843B LA-860-0A72F53E382C |
| Q2877 | UZ | 20 | site:gov.uz массовые мероприятия | – |
| Q2878 | UZ | 27 | site:gov.uz охрана труда | – |
| Q2879 | UZ | 28 | site:gov.uz непрерывность деятельности | – |
| Q2880 | UZ | 29 | site:gov.uz последствия наводнения | – |
| Q2881 | BY | 4 | site:gov.by преступность | – |
| Q2882 | BY | 5 | site:gov.by реестр предприятий | – |
| Q2883 | BY | 6 | site:gov.by судебная практика | – |
| Q2884 | BY | 8 | site:gov.by дипломатический протокол | – |
| Q2885 | BY | 11 | site:gov.by железнодорожный транспорт | – |
| Q2886 | BY | 12 | site:gov.by устойчивость инфраструктуры | – |
| Q2887 | BY | 13 | site:gov.by экологический мониторинг | – |
| Q2888 | BY | 19 | site:gov.by разрешение строительство | – |
| Q2889 | BY | 20 | site:gov.by массовые мероприятия | – |
| Q2890 | BY | 21 | site:gov.by дезинформация | – |
| Q2891 | BY | 22 | site:gov.by медиаграмотность | – |
| Q2892 | BY | 23 | site:gov.by законодательство | – |
| Q2893 | BY | 24 | site:gov.by перепись населения | – |
| Q2894 | BY | 26 | site:gov.by страхование рисков | – |
| Q2895 | BY | 27 | site:gov.by охрана труда | LA-112-FBA1988CA41A |
| Q2896 | BY | 28 | site:gov.by непрерывность деятельности | LA-112-61C6E9F49831 |
| Q2897 | BY | 29 | site:gov.by последствия наводнения | – |
| Q2898 | RU | 1 | site:gov.ru профилактика насилия | – |
| Q2899 | RU | 2 | site:gov.ru выборы | – |
| Q2900 | RU | 4 | site:gov.ru преступность | – |
| Q2901 | RU | 5 | site:gov.ru реестр предприятий | LA-643-35086807BF72 LA-643-BF3BCB718DA0 |
| Q2902 | RU | 6 | site:gov.ru судебная практика | LA-643-AF73C47BBDB8 LA-643-34A9822B36F7 |
| Q2903 | RU | 7 | site:gov.ru финансовая стабильность | LA-643-B06080FB8571 |
| Q2904 | RU | 8 | site:gov.ru дипломатический протокол | – |
| Q2905 | RU | 10 | site:gov.ru морской порт | LA-643-3484F0CD900E |
| Q2906 | RU | 11 | site:gov.ru железнодорожный транспорт | LA-643-43C0D61317B6 LA-643-3FE0E468B8CA LA-643-7BC4B0908B2A LA-643-989E162006AD LA-643-F9034C16E5FA LA-643-4B4CCE9B44AB LA-643-FE0A69367470 LA-643-404AD54257BE |
| Q2907 | RU | 12 | site:gov.ru устойчивость инфраструктуры | LA-643-7BC4B0908B2A |
| Q2908 | RU | 13 | site:gov.ru экологический мониторинг | LA-643-E389C38C0082 LA-643-286CFFDB5F82 |
| Q2909 | RU | 16 | site:gov.ru связь | – |
| Q2910 | RU | 19 | site:gov.ru разрешение строительство | LA-643-67F44F8D13DD LA-643-D4569296C95A |
| Q2911 | RU | 20 | site:gov.ru массовые мероприятия | LA-643-CC77C9B425ED |
| Q2912 | RU | 22 | site:gov.ru медиаграмотность | – |
| Q2913 | RU | 26 | site:gov.ru страхование рисков | – |
| Q2914 | RU | 28 | site:gov.ru непрерывность деятельности | LA-643-B32791A1CCBB |
| Q2915 | RU | 30 | site:gov.ru искусственный интеллект | LA-643-51F2D3CD9B06 LA-643-B475AAB5CA8F LA-643-CB4B8B1523A6 LA-643-515B8598B473 LA-643-12836BFEE415 |
| Q2916 | IT | 1 | site:gov.it prevenzione violenza | LA-380-CD34BCE16E8E LA-380-39219EF5D005 LA-380-5C1535BE9720 LA-380-BA81977D701A LA-380-DC6E777001F8 LA-380-E40674404AF7 |
| Q2917 | IT | 2 | site:gov.it elezioni | LA-380-95441A374B8F LA-380-FE527B1DEDC3 LA-380-9592012DB529 LA-380-6CA3B5D38FB4 |
| Q2918 | IT | 4 | site:gov.it criminalità | LA-380-6C422659A1CD LA-380-913FAC9709DC LA-380-B97D843F5DB2 LA-380-C5F1F1E706B8 |
| Q2919 | IT | 7 | site:gov.it stabilità finanziaria | – |
| Q2920 | IT | 10 | site:gov.it autorità portuale | LA-380-BC283E450765 LA-380-567AC39BCEA2 LA-380-03BC635EE9CA LA-380-D3FF43BFC8A8 |
| Q2921 | IT | 11 | site:gov.it ferrovie | – |
| Q2922 | IT | 13 | site:gov.it inquinamento | – |
| Q2923 | IT | 19 | site:gov.it permesso costruire | – |
| Q2924 | IT | 20 | site:gov.it sicurezza manifestazioni | LA-380-F4F3F4B15ACB LA-380-3901177DA478 LA-380-873E0EF15318 LA-380-0F911437242F LA-380-4811B71E49C1 |
| Q2925 | IT | 21 | site:gov.it disinformazione | LA-380-8F7921FBB50B LA-380-71C2BC9D3E83 |
| Q2926 | IT | 22 | site:gov.it alfabetizzazione mediatica | LA-380-2B967FAFB54F LA-380-F281889D27CD |
| Q2927 | IT | 23 | site:gov.it legislazione | – |
| Q2928 | IT | 25 | site:gov.it clima | – |
| Q2929 | IT | 26 | site:gov.it assicurazione catastrofi | – |
| Q2930 | IT | 28 | site:gov.it continuità operativa | LA-380-0AD9BAA5F6D0 |
| Q2931 | IT | 29 | site:gov.it valutazione alluvioni | LA-380-6F9B92AA961A |
| Q2932 | VA | 1 | site:va prevenzione violenza | LA-336-57785D0BA5F2 LA-336-388B5F2D69E8 LA-336-DEF6367A196F LA-336-7F2982BEFFCB |
| Q2933 | VA | 2 | site:va elezioni | – |
| Q2934 | VA | 3 | site:va scioperi | LA-336-C56023442435 |
| Q2935 | VA | 5 | site:va registro imprese | – |
| Q2936 | VA | 7 | site:va stabilità finanziaria | – |
| Q2937 | VA | 8 | site:va protocollo diplomatico | – |
| Q2938 | VA | 11 | site:va ferrovie | LA-336-8902E8B7AFFA |
| Q2939 | VA | 12 | site:va resilienza infrastrutture | LA-336-B618756C0CCF |
| Q2940 | VA | 13 | site:va inquinamento | – |
| Q2941 | VA | 14 | site:va sanità pubblica | LA-336-033202846CDD |
| Q2942 | VA | 15 | site:va protezione civile | – |
| Q2943 | VA | 16 | site:va telecomunicazioni | – |
| Q2944 | VA | 18 | site:va acqua potabile | – |
| Q2945 | VA | 19 | site:va permesso costruire | – |
| Q2946 | VA | 20 | site:va sicurezza manifestazioni | – |
| Q2947 | VA | 21 | site:va disinformazione | LA-336-2F016F3ABD5D |
| Q2948 | VA | 22 | site:va alfabetizzazione mediatica | LA-336-4C139973BDC4 |
| Q2949 | VA | 23 | site:va legislazione | LA-336-060E168CD0D0 LA-336-EF79D6D4582B |
| Q2950 | VA | 25 | site:va clima | – |
| Q2951 | VA | 26 | site:va assicurazione catastrofi | – |
| Q2952 | VA | 27 | site:va sicurezza lavoro | LA-336-59D9525F8463 |
| Q2953 | VA | 28 | site:va continuità operativa | – |
| Q2954 | VA | 29 | site:va valutazione alluvioni | – |
| Q2955 | VA | 30 | site:va intelligenza artificiale | LA-336-538385DCE7EA LA-336-400D7E4A6133 LA-336-ADCFD771BC99 |
| Q2956 | SM | 1 | site:sm prevenzione violenza | – |
| Q2957 | SM | 4 | site:sm criminalità | – |
| Q2958 | SM | 5 | site:sm registro imprese | – |
| Q2959 | SM | 6 | site:sm giurisprudenza | – |
| Q2960 | SM | 8 | site:sm protocollo diplomatico | – |
| Q2961 | SM | 11 | site:sm ferrovie | – |
| Q2962 | SM | 12 | site:sm resilienza infrastrutture | – |
| Q2963 | SM | 13 | site:sm inquinamento | – |
| Q2964 | SM | 15 | site:sm protezione civile | LA-674-BFC647FBEEB1 |
| Q2965 | SM | 17 | site:sm commercio estero | – |
| Q2966 | SM | 19 | site:sm permesso costruire | – |
| Q2967 | SM | 20 | site:sm sicurezza manifestazioni | – |
| Q2968 | SM | 22 | site:sm alfabetizzazione mediatica | – |
| Q2969 | SM | 23 | site:sm legislazione | – |
| Q2970 | SM | 24 | site:sm censimento | – |
| Q2971 | SM | 26 | site:sm assicurazione catastrofi | – |
| Q2972 | SM | 28 | site:sm continuità operativa | – |
| Q2973 | SM | 29 | site:sm valutazione alluvioni | – |
| Q2974 | NO | 1 | site:no voldsforebygging | LA-578-8594AFA8EA10 |
| Q2975 | NO | 4 | site:no kriminalstatistikk | – |
| Q2976 | NO | 5 | site:no foretaksregister | – |
| Q2977 | NO | 6 | site:no domstol | – |
| Q2978 | NO | 7 | site:no finansiell stabilitet | – |
| Q2979 | NO | 8 | site:no diplomatisk protokoll | – |
| Q2980 | NO | 10 | site:no havn | – |
| Q2981 | NO | 11 | site:no jernbane | LA-578-4FADD93D0E31 |
| Q2982 | NO | 12 | site:no infrastruktur beredskap | – |
| Q2983 | NO | 15 | site:no samfunnssikkerhet | LA-578-89F142634176 LA-578-C311A4B2E667 LA-578-33F3A58DE8C1 LA-578-53BA64466D22 LA-578-8A0327A380CC |
| Q2984 | NO | 16 | site:no telekommunikasjon | – |
| Q2985 | NO | 19 | site:no byggetillatelse | – |
| Q2986 | NO | 20 | site:no arrangement sikkerhet | LA-578-77B1F0B6F7C0 |
| Q2987 | NO | 21 | site:no desinformasjon | – |
| Q2988 | NO | 22 | site:no kildekritikk | – |
| Q2989 | NO | 26 | site:no naturskadeforsikring | – |
| Q2990 | NO | 28 | site:no kontinuitetsplanlegging | LA-578-F535C165C8D8 LA-578-0DEEFD49AB6B |
| Q2991 | NO | 29 | site:no evaluering flom | – |
| Q2992 | BV | 1 | site:npolar.no Bouvet Island voldsforebygging | – |
| Q2993 | BV | 2 | site:npolar.no Bouvet Island valgresultater | – |
| Q2994 | BV | 3 | site:npolar.no Bouvet Island arbeidskonflikter | – |
| Q2995 | BV | 4 | site:npolar.no Bouvet Island kriminalstatistikk | – |
| Q2996 | BV | 5 | site:npolar.no Bouvet Island foretaksregister | – |
| Q2997 | BV | 6 | site:npolar.no Bouvet Island domstol | – |
| Q2998 | BV | 7 | site:npolar.no Bouvet Island finansiell stabilitet | – |
| Q2999 | BV | 8 | site:npolar.no Bouvet Island diplomatisk protokoll | – |
| Q3000 | BV | 11 | site:npolar.no Bouvet Island jernbane | – |
| Q3001 | BV | 12 | site:npolar.no Bouvet Island infrastruktur beredskap | – |
| Q3002 | BV | 13 | site:npolar.no Bouvet Island miljøovervåking | LA-074-A45B1882932F |
| Q3003 | BV | 14 | site:npolar.no Bouvet Island folkehelse | – |
| Q3004 | BV | 15 | site:npolar.no Bouvet Island samfunnssikkerhet | – |
| Q3005 | BV | 16 | site:npolar.no Bouvet Island telekommunikasjon | – |
| Q3006 | BV | 18 | site:npolar.no Bouvet Island drikkevann | – |
| Q3007 | BV | 19 | site:npolar.no Bouvet Island byggetillatelse | – |
| Q3008 | BV | 20 | site:npolar.no Bouvet Island arrangement sikkerhet | – |
| Q3009 | BV | 21 | site:npolar.no Bouvet Island desinformasjon | – |
| Q3010 | BV | 22 | site:npolar.no Bouvet Island kildekritikk | – |
| Q3011 | BV | 24 | site:npolar.no Bouvet Island folketelling | – |
| Q3012 | BV | 26 | site:npolar.no Bouvet Island naturskadeforsikring | – |
| Q3013 | BV | 27 | site:npolar.no Bouvet Island arbeidsmiljø | – |
| Q3014 | BV | 28 | site:npolar.no Bouvet Island kontinuitetsplanlegging | – |
| Q3015 | BV | 29 | site:npolar.no Bouvet Island evaluering flom | – |
| Q3016 | BV | 30 | site:npolar.no Bouvet Island kunstig intelligens | – |
| Q3017 | SJ | 1 | site:sysselmesteren.no Svalbard and Jan Mayen Islands voldsforebygging | – |
| Q3018 | SJ | 2 | site:sysselmesteren.no Svalbard and Jan Mayen Islands valgresultater | – |
| Q3019 | SJ | 3 | site:sysselmesteren.no Svalbard and Jan Mayen Islands arbeidskonflikter | – |
| Q3020 | SJ | 4 | site:sysselmesteren.no Svalbard and Jan Mayen Islands kriminalstatistikk | – |
| Q3021 | SJ | 5 | site:sysselmesteren.no Svalbard and Jan Mayen Islands foretaksregister | – |
| Q3022 | SJ | 6 | site:sysselmesteren.no Svalbard and Jan Mayen Islands domstol | – |
| Q3023 | SJ | 7 | site:sysselmesteren.no Svalbard and Jan Mayen Islands finansiell stabilitet | – |
| Q3024 | SJ | 8 | site:sysselmesteren.no Svalbard and Jan Mayen Islands diplomatisk protokoll | – |
| Q3025 | SJ | 11 | site:sysselmesteren.no Svalbard and Jan Mayen Islands jernbane | – |
| Q3026 | SJ | 12 | site:sysselmesteren.no Svalbard and Jan Mayen Islands infrastruktur beredskap | – |
| Q3027 | SJ | 13 | site:sysselmesteren.no Svalbard and Jan Mayen Islands miljøovervåking | LA-744-D5AC95E5A8B1 |
| Q3028 | SJ | 14 | site:sysselmesteren.no Svalbard and Jan Mayen Islands folkehelse | – |
| Q3029 | SJ | 15 | site:sysselmesteren.no Svalbard and Jan Mayen Islands samfunnssikkerhet | LA-744-37847C4660C1 LA-744-EC7E79859AC2 LA-744-10B97A1BB76B LA-744-7F444B1D4CD8 LA-744-56CCA3AE682F |
| Q3030 | SJ | 16 | site:sysselmesteren.no Svalbard and Jan Mayen Islands telekommunikasjon | – |
| Q3031 | SJ | 17 | site:sysselmesteren.no Svalbard and Jan Mayen Islands utenrikshandel | – |
| Q3032 | SJ | 19 | site:sysselmesteren.no Svalbard and Jan Mayen Islands byggetillatelse | – |
| Q3033 | SJ | 20 | site:sysselmesteren.no Svalbard and Jan Mayen Islands arrangement sikkerhet | – |
| Q3034 | SJ | 21 | site:sysselmesteren.no Svalbard and Jan Mayen Islands desinformasjon | – |
| Q3035 | SJ | 22 | site:sysselmesteren.no Svalbard and Jan Mayen Islands kildekritikk | – |
| Q3036 | SJ | 23 | site:sysselmesteren.no Svalbard and Jan Mayen Islands lovgivning | – |
| Q3037 | SJ | 25 | site:sysselmesteren.no Svalbard and Jan Mayen Islands vær | – |
| Q3038 | SJ | 26 | site:sysselmesteren.no Svalbard and Jan Mayen Islands naturskadeforsikring | – |
| Q3039 | SJ | 27 | site:sysselmesteren.no Svalbard and Jan Mayen Islands arbeidsmiljø | – |
| Q3040 | SJ | 28 | site:sysselmesteren.no Svalbard and Jan Mayen Islands kontinuitetsplanlegging | – |
| Q3041 | SJ | 29 | site:sysselmesteren.no Svalbard and Jan Mayen Islands evaluering flom | – |
| Q3042 | SJ | 30 | site:sysselmesteren.no Svalbard and Jan Mayen Islands kunstig intelligens | – |
| Q3043 | DK | 1 | site:dk vold forebyggelse | – |
| Q3044 | DK | 4 | site:dk kriminalstatistik | LA-208-976038D58785 |
| Q3045 | DK | 5 | site:dk virksomhedsregister | – |
| Q3046 | DK | 7 | site:dk finansiel stabilitet | – |
| Q3047 | DK | 8 | site:dk diplomatisk protokol | – |
| Q3048 | DK | 11 | site:dk jernbane | – |
| Q3049 | DK | 12 | site:dk infrastruktur beredskab | LA-208-BDA9469AC6DC |
| Q3050 | DK | 13 | site:dk miljøovervågning | – |
| Q3051 | DK | 15 | site:dk beredskab | – |
| Q3052 | DK | 16 | site:dk telekommunikation | – |
| Q3053 | DK | 18 | site:dk drikkevand | – |
| Q3054 | DK | 19 | site:dk byggetilladelse | LA-208-EB3F3BA3E2C4 |
| Q3055 | DK | 20 | site:dk arrangement tilladelse | LA-208-96F714EA1C42 LA-208-B951A213BAD8 LA-208-A636E265DE15 LA-208-10608A246F79 LA-208-CB8AD755264C LA-208-27B3D72DEA61 LA-208-97404D7C9B46 LA-208-2ADB41A3EFAD LA-208-742617B7EEA1 LA-208-FC228B376236 |
| Q3056 | DK | 21 | site:dk desinformation | – |
| Q3057 | DK | 22 | site:dk kildekritik | – |
| Q3058 | DK | 26 | site:dk naturskadeforsikring | – |
| Q3059 | DK | 28 | site:dk kontinuitetsplanlægning | – |
| Q3060 | DK | 29 | site:dk evaluering oversvømmelse | – |
| Q3061 | GL | 1 | site:naalakkersuisut.gl vold forebyggelse | LA-304-C8FF8CE7CEFE |
| Q3062 | GL | 2 | site:naalakkersuisut.gl valgresultater | – |
| Q3063 | GL | 3 | site:naalakkersuisut.gl arbejdskonflikter | – |
| Q3064 | GL | 5 | site:naalakkersuisut.gl virksomhedsregister | – |
| Q3065 | GL | 6 | site:naalakkersuisut.gl domstole | – |
| Q3066 | GL | 7 | site:naalakkersuisut.gl finansiel stabilitet | – |
| Q3067 | GL | 8 | site:naalakkersuisut.gl diplomatisk protokol | – |
| Q3068 | GL | 10 | site:naalakkersuisut.gl havn | – |
| Q3069 | GL | 11 | site:naalakkersuisut.gl jernbane | – |
| Q3070 | GL | 12 | site:naalakkersuisut.gl infrastruktur beredskab | – |
| Q3071 | GL | 13 | site:naalakkersuisut.gl miljøovervågning | – |
| Q3072 | GL | 14 | site:naalakkersuisut.gl folkesundhed | – |
| Q3073 | GL | 15 | site:naalakkersuisut.gl beredskab | – |
| Q3074 | GL | 16 | site:naalakkersuisut.gl telekommunikation | – |
| Q3075 | GL | 19 | site:naalakkersuisut.gl byggetilladelse | – |
| Q3076 | GL | 20 | site:naalakkersuisut.gl arrangement tilladelse | – |
| Q3077 | GL | 21 | site:naalakkersuisut.gl desinformation | – |
| Q3078 | GL | 22 | site:naalakkersuisut.gl kildekritik | – |
| Q3079 | GL | 24 | site:naalakkersuisut.gl folketælling | – |
| Q3080 | GL | 26 | site:naalakkersuisut.gl naturskadeforsikring | – |
| Q3081 | GL | 27 | site:naalakkersuisut.gl arbejdsmiljø | LA-304-9BCD2237CC38 LA-304-1BC17E2CB0AB |
| Q3082 | GL | 28 | site:naalakkersuisut.gl kontinuitetsplanlægning | – |
| Q3083 | GL | 29 | site:naalakkersuisut.gl evaluering oversvømmelse | – |
| Q3084 | GL | 30 | site:naalakkersuisut.gl kunstig intelligens | – |
| Q3085 | FO | 1 | site:fo vold forebyggelse | – |
| Q3086 | FO | 2 | site:fo valgresultater | – |
| Q3087 | FO | 4 | site:fo kriminalstatistik | – |
| Q3088 | FO | 5 | site:fo virksomhedsregister | – |
| Q3089 | FO | 7 | site:fo finansiel stabilitet | – |
| Q3090 | FO | 8 | site:fo diplomatisk protokol | LA-234-88B455E49A47 |
| Q3091 | FO | 10 | site:fo havn | – |
| Q3092 | FO | 11 | site:fo jernbane | – |
| Q3093 | FO | 12 | site:fo infrastruktur beredskab | – |
| Q3094 | FO | 13 | site:fo miljøovervågning | – |
| Q3095 | FO | 14 | site:fo folkesundhed | – |
| Q3096 | FO | 15 | site:fo beredskab | – |
| Q3097 | FO | 16 | site:fo telekommunikation | – |
| Q3098 | FO | 18 | site:fo drikkevand | – |
| Q3099 | FO | 19 | site:fo byggetilladelse | – |
| Q3100 | FO | 20 | site:fo arrangement tilladelse | – |
| Q3101 | FO | 21 | site:fo desinformation | – |
| Q3102 | FO | 22 | site:fo kildekritik | – |
| Q3103 | FO | 23 | site:fo lovgivning | – |
| Q3104 | FO | 25 | site:fo klima | – |
| Q3105 | FO | 26 | site:fo naturskadeforsikring | – |
| Q3106 | FO | 27 | site:fo arbejdsmiljø | – |
| Q3107 | FO | 28 | site:fo kontinuitetsplanlægning | – |
| Q3108 | FO | 29 | site:fo evaluering oversvømmelse | – |
| Q3109 | FO | 30 | site:fo kunstig intelligens | – |
| Q3110 | SE | 4 | site:se brottsstatistik | – |
| Q3111 | SE | 5 | site:se företagsregister | – |
| Q3112 | SE | 7 | site:se finansiell stabilitet | LA-752-9B0ED132D017 LA-752-5D1677F54B0A |
| Q3113 | SE | 11 | site:se järnväg | – |
| Q3114 | SE | 12 | site:se infrastruktur beredskap | – |
| Q3115 | SE | 13 | site:se miljöövervakning | – |
| Q3116 | SE | 18 | site:se dricksvatten | – |
| Q3117 | SE | 19 | site:se bygglov | LA-752-CF08559E1CDE LA-752-1B9DFADFAB6D LA-752-A2117529B383 |
| Q3118 | SE | 20 | site:se evenemang säkerhet | LA-752-50C8AAD2A97D |
| Q3119 | SE | 22 | site:se källkritik | LA-752-A5AD319BCB19 LA-752-E96726F80711 LA-752-AF9E16472226 |
| Q3120 | SE | 25 | site:se klimat | – |
| Q3121 | SE | 26 | site:se naturskador försäkring | – |
| Q3122 | SE | 28 | site:se kontinuitetshantering | LA-752-BA48BE358FB5 |
| Q3123 | SE | 29 | site:se utvärdering översvämning | – |
| Q3124 | AX | 1 | site:ax Åland Islands våldsprevention | – |
| Q3125 | AX | 2 | site:ax Åland Islands valresultat | – |
| Q3126 | AX | 3 | site:ax Åland Islands arbetskonflikter | – |
| Q3127 | AX | 4 | site:ax Åland Islands brottsstatistik | – |
| Q3128 | AX | 5 | site:ax Åland Islands företagsregister | – |
| Q3129 | AX | 6 | site:ax Åland Islands rättspraxis | – |
| Q3130 | AX | 7 | site:ax Åland Islands finansiell stabilitet | – |
| Q3131 | AX | 8 | site:ax Åland Islands diplomatiskt protokoll | – |
| Q3132 | AX | 11 | site:ax Åland Islands järnväg | – |
| Q3133 | AX | 12 | site:ax Åland Islands infrastruktur beredskap | – |
| Q3134 | AX | 13 | site:ax Åland Islands miljöövervakning | – |
| Q3135 | AX | 14 | site:ax Åland Islands folkhälsa | – |
| Q3136 | AX | 15 | site:ax Åland Islands krisberedskap | – |
| Q3137 | AX | 16 | site:ax Åland Islands telekommunikation | – |
| Q3138 | AX | 18 | site:ax Åland Islands dricksvatten | LA-248-8AFE3F6569A0 |
| Q3139 | AX | 19 | site:ax Åland Islands bygglov | – |
| Q3140 | AX | 20 | site:ax Åland Islands evenemang säkerhet | – |
| Q3141 | AX | 21 | site:ax Åland Islands desinformation | – |
| Q3142 | AX | 22 | site:ax Åland Islands källkritik | – |
| Q3143 | AX | 23 | site:ax Åland Islands lagstiftning | LA-248-AE222EAA24FA |
| Q3144 | AX | 25 | site:ax Åland Islands klimat | – |
| Q3145 | AX | 26 | site:ax Åland Islands naturskador försäkring | – |
| Q3146 | AX | 27 | site:ax Åland Islands arbetsmiljö | – |
| Q3147 | AX | 28 | site:ax Åland Islands kontinuitetshantering | – |
| Q3148 | AX | 29 | site:ax Åland Islands utvärdering översvämning | – |
| Q3149 | AX | 30 | site:ax Åland Islands artificiell intelligens | – |
| Q3150 | ET | 1 | site:gov.et የጥቃት መከላከል | – |
| Q3151 | ET | 2 | site:gov.et ምርጫ | LA-231-17B9AF45FF1E LA-231-3B0EEC2F49F4 |
| Q3152 | ET | 3 | site:gov.et የሥራ ክርክር | – |
| Q3153 | ET | 4 | site:gov.et ወንጀል | LA-231-C19A2810FA6C LA-231-21CBAC6ABD65 |
| Q3154 | ET | 5 | site:gov.et ንግድ ምዝገባ | – |
| Q3155 | ET | 8 | site:gov.et ዲፕሎማሲ | – |
| Q3156 | ET | 12 | site:gov.et መሠረተ ልማት | LA-231-1EE0F6ADB29A LA-231-6F96DED35F77 LA-231-1B611660F91E |
| Q3157 | ET | 13 | site:gov.et አካባቢ ብክለት | LA-231-1FDEC028BF94 |
| Q3158 | ET | 19 | site:gov.et ግንባታ ፈቃድ | LA-231-E93B62B4EB33 LA-231-5F57154993CC |
| Q3159 | ET | 20 | site:gov.et ሕዝባዊ ስብሰባ | – |
| Q3160 | ET | 21 | site:gov.et የሐሰት መረጃ | – |
| Q3161 | ET | 23 | site:gov.et አዋጅ | – |
| Q3162 | ET | 28 | site:gov.et የሥራ ቀጣይነት | – |
| Q3163 | SO | 1 | site:gov.so ka hortagga rabshadaha | – |
| Q3164 | SO | 3 | site:gov.so khilaafaadka shaqada | – |
| Q3165 | SO | 4 | site:gov.so dambiyada | – |
| Q3166 | SO | 7 | site:gov.so xasilloonida maaliyadda | LA-706-22CCF8E5AF13 |
| Q3167 | SO | 11 | site:gov.so tareen | – |
| Q3168 | SO | 12 | site:gov.so kaabayaasha dhaqaalaha | – |
| Q3169 | SO | 20 | site:gov.so munaasabadaha | – |
| Q3170 | SO | 21 | site:gov.so wararka been abuurka | – |
| Q3171 | SO | 22 | site:gov.so aqoonta warbaahinta | – |
| Q3172 | SO | 25 | site:gov.so cimilada | – |
| Q3173 | SO | 28 | site:gov.so joogtaynta ganacsiga | – |
| Q3174 | SO | 30 | site:gov.so sirdoonka macmalka | LA-706-3E25D321691D |
| Q3175 | TZ | 15 | site:go.tz maafa | – |
| Q3176 | TZ | 20 | site:go.tz usalama mikusanyiko | – |
| Q3177 | TZ | 21 | site:go.tz taarifa potofu | LA-834-AD68B7E264C3 |
| Q3178 | TZ | 25 | site:go.tz hali ya hewa | LA-834-EEA03D29B11E |
| Q3179 | TZ | 29 | site:go.tz tathmini mafuriko | LA-834-32C8B69A4DF0 |
| Q3180 | CN | 1 | site:gov.cn 暴力预防 | – |
| Q3181 | CN | 3 | site:gov.cn 劳动争议 | LA-156-F011DBC619C1 LA-156-AA153BE07591 LA-156-33CC18928A92 LA-156-F6D619ECBB76 |
| Q3182 | CN | 4 | site:gov.cn 犯罪统计 | – |
| Q3183 | CN | 5 | site:gov.cn 企业登记 | LA-156-1F3E4F6969DE |
| Q3184 | CN | 7 | site:gov.cn 金融稳定 | LA-156-A56F635ABB47 |
| Q3185 | CN | 10 | site:gov.cn 港口管理 | LA-156-7E2EB8A324AF |
| Q3186 | CN | 12 | site:gov.cn 基础设施韧性 | – |
| Q3187 | CN | 16 | site:gov.cn 通信管理 | LA-156-A63B4D00C210 LA-156-50AA0D2B98FC |
| Q3188 | CN | 19 | site:gov.cn 建筑施工许可 | – |
| Q3189 | CN | 20 | site:gov.cn 大型群众性活动安全 | LA-156-8A6E32E73CA6 LA-156-699483F59461 |
| Q3190 | CN | 21 | site:gov.cn 辟谣 | – |
| Q3191 | CN | 23 | site:gov.cn 法律法规 | LA-156-17AE33619758 LA-156-E076B2016172 LA-156-3EEE42F98F45 LA-156-5DD01D0AF05D LA-156-A6BC4D7338E4 LA-156-2F9EDD7D39FC LA-156-0FC8FD3E3F60 |
| Q3192 | CN | 25 | site:gov.cn 气象灾害 | – |
| Q3193 | CN | 28 | site:gov.cn 业务连续性 | LA-156-6FD77B7CE82F LA-156-617F3B5A18BA |
| Q3194 | MO | 1 | site:gov.mo 預防暴力 | – |
| Q3195 | MO | 3 | site:gov.mo 勞資糾紛 | LA-446-0E891F2B9824 LA-446-913268A02B62 |
| Q3196 | MO | 6 | site:gov.mo 法院裁判 | – |
| Q3197 | MO | 8 | site:gov.mo 外交禮賓 | – |
| Q3198 | MO | 10 | site:gov.mo 港口管理 | LA-446-BBC087C193B5 |
| Q3199 | MO | 11 | site:gov.mo 輕軌 | LA-446-925C01F85F73 LA-446-37B37DAD5CC8 LA-446-7E2E7EAB7057 |
| Q3200 | MO | 12 | site:gov.mo 基礎設施 | LA-446-3335A59EAF9A LA-446-261909230CE6 LA-446-9D5CF16A9C75 |
| Q3201 | MO | 15 | site:gov.mo 民防 | LA-446-A3D809512445 LA-446-7735F99112E9 |
| Q3202 | MO | 16 | site:gov.mo 電信監管 | – |
| Q3203 | MO | 19 | site:gov.mo 建築准照 | – |
| Q3204 | MO | 20 | site:gov.mo 大型活動安全 | LA-446-9332432885CD |
| Q3205 | MO | 21 | site:gov.mo 謠言 | – |
| Q3206 | MO | 22 | site:gov.mo 媒體素養 | – |
| Q3207 | MO | 23 | site:gov.mo 法例 | LA-446-2D8065D7CC38 LA-446-605E2E3841BE LA-446-0CB60BABB00F LA-446-F31D0E37BA5E LA-446-2D655EE027A8 LA-446-03F7BCAF95C6 LA-446-A68C1617D4B7 LA-446-88EA51AAB53F LA-446-0B6DB5941F0F LA-446-AD79AD31F489 |
| Q3208 | MO | 26 | site:gov.mo 災害保險 | – |
| Q3209 | MO | 29 | site:gov.mo 颱風檢討 | – |
| Q3210 | MO | 30 | site:gov.mo 人工智能 | LA-446-0F063C2EC527 LA-446-004184ED0076 LA-446-2853C7865EF1 LA-446-31598C18DAA6 LA-446-8EF5899BC603 LA-446-B8D69F968BD5 LA-446-7DE03B8069BB LA-446-7BEBAB2C1FEB LA-446-BB3B04D650E0 LA-446-4B0A9C3794CE LA-446-06FDC4542DE5 LA-446-CDF31A530300 |
| Q3211 | KP | 1 | site:kp 폭력예방 | – |
| Q3212 | KP | 3 | site:kp 로동쟁의 | – |
| Q3213 | KP | 4 | site:kp 범죄통계 | – |
| Q3214 | KP | 5 | site:kp 기업등록 | – |
| Q3215 | KP | 7 | site:kp 금융안정 | – |
| Q3216 | KP | 11 | site:kp 철도운수 | – |
| Q3217 | KP | 12 | site:kp 하부구조 | – |
| Q3218 | KP | 13 | site:kp 환경오염 | – |
| Q3219 | KP | 17 | site:kp 무역통계 | – |
| Q3220 | KP | 19 | site:kp 건설허가 | – |
| Q3221 | KP | 20 | site:kp 대중행사 | – |
| Q3222 | KP | 21 | site:kp 허위정보 | – |
| Q3223 | KP | 22 | site:kp 미디어교육 | – |
| Q3224 | KP | 23 | site:kp 법률 | – |
| Q3225 | KP | 24 | site:kp 인구조사 | LA-408-C5C4B903EA06 |
| Q3226 | KP | 26 | site:kp 재해보험 | – |
| Q3227 | KP | 27 | site:kp 로동안전 | – |
| Q3228 | KP | 28 | site:kp 업무연속성 | – |
| Q3229 | KP | 29 | site:kp 재해복구 | – |
| Q3230 | JP | 1 | site:go.jp 暴力防止 | LA-392-014D890F9B6A LA-392-024FAC9331CB |
| Q3231 | JP | 5 | site:go.jp 法人登記 | LA-392-F0437DA2F3DA |
| Q3232 | JP | 7 | site:go.jp 金融システムレポート | LA-392-3EB67E4C1807 |
| Q3233 | JP | 11 | site:go.jp 鉄道輸送 | LA-392-E0AAC6589570 LA-392-B38D57E67572 |
| Q3234 | JP | 12 | site:go.jp インフラ強靭化 | – |
| Q3235 | JP | 18 | site:go.jp 水道水質 | LA-392-3E649F1C0953 |
| Q3236 | JP | 20 | site:go.jp イベント安全対策 | – |
| Q3237 | JP | 29 | site:go.jp 災害検証 | – |
| Q3238 | JP | 30 | site:go.jp 人工知能戦略 | LA-392-9B074BB58DAB LA-392-EEB44EEB9213 LA-392-D65D62F48B51 LA-392-C79E9F884C5A LA-392-CD803F7C8AB0 LA-392-6A87F502057F LA-392-972FEF2A4668 |
| Q3239 | MN | 3 | site:gov.mn хөдөлмөрийн маргаан | LA-496-6183DA158B76 LA-496-C98DFD1006AA LA-496-B29F91ECE746 LA-496-C67359D4541D |
| Q3240 | MN | 5 | site:gov.mn хуулийн этгээдийн бүртгэл | LA-496-E8BC9339B0F3 LA-496-34F25E1FE583 |
| Q3241 | MN | 8 | site:gov.mn дипломат ёслол | – |
| Q3242 | MN | 19 | site:gov.mn барилгын зөвшөөрөл | LA-496-E350A6D5A7E1 |
| Q3243 | MN | 20 | site:gov.mn олон нийтийн арга хэмжээ | – |
| Q3244 | MN | 21 | site:gov.mn худал мэдээлэл | LA-496-CC04033A248F LA-496-472BFC2B3FE5 LA-496-429EC289A406 |
| Q3245 | MN | 26 | site:gov.mn гамшгийн даатгал | – |
| Q3246 | MN | 28 | site:gov.mn тасралтгүй ажиллагаа | LA-496-D5F896FCC933 LA-496-7021EB7CCA9D |
| Q3247 | KR | 3 | site:go.kr 노동쟁의 | LA-410-0E987275B212 |
| Q3248 | KR | 5 | site:go.kr 사업자등록 | – |
| Q3249 | KR | 10 | site:go.kr 항만관리 | – |
| Q3250 | KR | 11 | site:go.kr 철도교통 | – |
| Q3251 | KR | 12 | site:go.kr 기반시설 안전 | – |
| Q3252 | KR | 13 | site:go.kr 환경오염 | – |
| Q3253 | KR | 19 | site:go.kr 건축허가 | – |
| Q3254 | KR | 20 | site:go.kr 지역축제 안전관리 | LA-410-5228C0D19DEA |
| Q3255 | KR | 21 | site:go.kr 허위정보 | – |
| Q3256 | KR | 22 | site:go.kr 미디어 리터러시 | – |
| Q3257 | KR | 25 | site:go.kr 기상청 | – |
| Q3258 | KR | 26 | site:go.kr 풍수해보험 | – |
| Q3259 | KR | 28 | site:go.kr 업무연속성 | – |
| Q3260 | BN | 1 | site:gov.bn pencegahan keganasan | – |
| Q3261 | BN | 2 | site:gov.bn pilihan raya | – |
| Q3262 | BN | 3 | site:gov.bn pertikaian perusahaan | – |
| Q3263 | BN | 4 | site:gov.bn statistik jenayah | LA-096-7687E4CB4F33 |
| Q3264 | BN | 8 | site:gov.bn protokol diplomatik | LA-096-63BB4E17D201 |
| Q3265 | BN | 11 | site:gov.bn kereta api | – |
| Q3266 | BN | 12 | site:gov.bn infrastruktur | LA-096-85ECA0BAA26C LA-096-9791D3993880 |
| Q3267 | BN | 13 | site:gov.bn pencemaran alam | – |
| Q3268 | BN | 20 | site:gov.bn keselamatan acara | – |
| Q3269 | BN | 21 | site:gov.bn berita palsu | LA-096-900A5DF31804 |
| Q3270 | BN | 22 | site:gov.bn literasi media | – |
| Q3271 | BN | 26 | site:gov.bn insurans bencana | – |
| Q3272 | BN | 30 | site:gov.bn kecerdasan buatan | LA-096-86E90757F17A LA-096-DB382E7D41E7 |
| Q3273 | KH | 1 | site:gov.kh ការទប់ស្កាត់អំពើហិង្សា | LA-116-FD6F25F3ACB5 |
| Q3274 | KH | 3 | site:gov.kh វិវាទការងារ | LA-116-6DDB800955C1 |
| Q3275 | KH | 4 | site:gov.kh បទល្មើស | LA-116-1ABF90A0447F |
| Q3276 | KH | 8 | site:gov.kh ពិធីការទូត | – |
| Q3277 | KH | 10 | site:gov.kh កំពង់ផែ | – |
| Q3278 | KH | 12 | site:gov.kh ហេដ្ឋារចនាសម្ព័ន្ធ | – |
| Q3279 | KH | 19 | site:gov.kh លិខិតអនុញ្ញាតសាងសង់ | LA-116-62D9520CD0D5 LA-116-DDC2A721582C LA-116-D0F10E2ED6D5 |
| Q3280 | KH | 20 | site:gov.kh ព្រឹត្តិការណ៍ | – |
| Q3281 | KH | 21 | site:gov.kh ព័ត៌មានក្លែងក្លាយ | LA-116-3D8DFFCA59D4 LA-116-944AD5327A89 LA-116-6B5DA97CC254 LA-116-B2D9BBEC3813 LA-116-648863255666 LA-116-9B8A5BDB2CC7 LA-116-9D3F60FA2AD7 LA-116-7FE406672DB5 LA-116-242F0DF77F62 LA-116-A2F570E2B93F |
| Q3282 | KH | 22 | site:gov.kh អក្ខរកម្មប្រព័ន្ធផ្សព្វផ្សាយ | – |
| Q3283 | KH | 28 | site:gov.kh និរន្តរភាពអាជីវកម្ម | – |
| Q3284 | ID | 2 | site:go.id hasil pemilu | – |
| Q3285 | ID | 3 | site:go.id perselisihan hubungan industrial | LA-360-97568BB64650 LA-360-B5B69B25528D LA-360-30FFCC51D883 LA-360-4D4A71B053C2 LA-360-7ED928D8C8BB LA-360-7B7318B50DB0 LA-360-D3729A576DFF LA-360-1DF2E9AA2954 |
| Q3286 | ID | 5 | site:go.id pendaftaran perusahaan | – |
| Q3287 | ID | 6 | site:go.id putusan pengadilan | – |
| Q3288 | ID | 8 | site:go.id protokol diplomatik | – |
| Q3289 | ID | 22 | site:go.id literasi media | LA-360-1BC9E3C0A3D9 LA-360-AA44970DD488 |
| Q3290 | ID | 23 | site:go.id peraturan perundangan | LA-360-0D15397FF48D LA-360-3135BDDF7F2A |
| Q3291 | LA | 1 | site:gov.la ປ້ອງກັນຄວາມຮຸນແຮງ | – |
| Q3292 | LA | 2 | site:gov.la ເລືອກຕັ້ງ | LA-418-B2C3E30FE7D3 LA-418-5A4C9BF38DD4 LA-418-914FA75CB8B8 |
| Q3293 | LA | 3 | site:gov.la ຂໍ້ຂັດແຍ່ງແຮງງານ | – |
| Q3294 | LA | 4 | site:gov.la ອາຊະຍາກຳ | – |
| Q3295 | LA | 5 | site:gov.la ທະບຽນວິສາຫະກິດ | LA-418-8D7FA31D1FD9 LA-418-07A183E14BCE LA-418-0459A13E3974 |
| Q3296 | LA | 8 | site:gov.la ການທູດ | – |
| Q3297 | LA | 10 | site:gov.la ທ່າເຮືອ | – |
| Q3298 | LA | 12 | site:gov.la ໂຄງລ່າງ | LA-418-290E5F1ABCFD |
| Q3299 | LA | 19 | site:gov.la ໃບອະນຸຍາດກໍ່ສ້າງ | – |
| Q3300 | LA | 20 | site:gov.la ການຈັດງານ | – |
| Q3301 | LA | 22 | site:gov.la ສື່ມວນຊົນ | – |
| Q3302 | LA | 27 | site:gov.la ຄວາມປອດໄພແຮງງານ | – |
| Q3303 | LA | 28 | site:gov.la ຄວາມຕໍ່ເນື່ອງ | LA-418-4E703922C789 LA-418-8D1754E2CFEE LA-418-E6229B53B792 |
| Q3304 | LA | 29 | site:gov.la ປະເມີນໄພພິບັດ | – |
| Q3305 | MY | 2 | site:gov.my keputusan pilihan raya | LA-458-66E6B3ACA6A3 LA-458-64ACB5ECA237 LA-458-C6E9FCA205E8 |
| Q3306 | MY | 6 | site:gov.my penghakiman mahkamah | LA-458-D75555B058FA |
| Q3307 | MY | 8 | site:gov.my protokol diplomatik | – |
| Q3308 | MY | 11 | site:gov.my kereta api | – |
| Q3309 | MY | 12 | site:gov.my daya tahan infrastruktur | – |
| Q3310 | MY | 16 | site:gov.my telekomunikasi | – |
| Q3311 | MY | 19 | site:gov.my kelulusan bangunan | LA-458-71156CDBDBB2 |
| Q3312 | MY | 20 | site:gov.my permit acara | – |
| Q3313 | MY | 21 | site:gov.my berita palsu | LA-458-5AA4686CDF01 LA-458-8C174D248219 LA-458-CB1CBE86678F LA-458-E4513FE247EE LA-458-A491D23F375C LA-458-2F20CD62A355 |
| Q3314 | MY | 22 | site:gov.my literasi media | LA-458-7192D1D4DACA LA-458-D04DA39D7629 LA-458-44675842B15C |
| Q3315 | MY | 23 | site:gov.my undang-undang | – |
| Q3316 | MY | 24 | site:gov.my banci penduduk | – |
| Q3317 | MY | 29 | site:gov.my penilaian banjir | LA-458-CA9A7414C14C |
| Q3318 | MM | 1 | site:gov.mm အကြမ်းဖက်မှုကာကွယ်ရေး | – |
| Q3319 | MM | 3 | site:gov.mm အလုပ်သမားအငြင်းပွားမှု | – |
| Q3320 | MM | 5 | site:gov.mm ကုမ္ပဏီမှတ်ပုံတင် | – |
| Q3321 | MM | 6 | site:gov.mm တရားစီရင်ထုံး | – |
| Q3322 | MM | 12 | site:gov.mm အခြေခံအဆောက်အအုံ | – |
| Q3323 | MM | 13 | site:gov.mm ပတ်ဝန်းကျင်ညစ်ညမ်းမှု | – |
| Q3324 | MM | 15 | site:gov.mm သဘာဝဘေးအန္တရာယ် | LA-104-1CA0CB8AFDEE LA-104-F787E7494409 LA-104-A633DB149668 LA-104-7194C1966944 LA-104-1E18E1D46280 LA-104-2060D247E875 |
| Q3325 | MM | 20 | site:gov.mm အခမ်းအနား | – |
| Q3326 | MM | 22 | site:gov.mm မီဒီယာအသိပညာ | – |
| Q3327 | MM | 23 | site:gov.mm ဥပဒေ | LA-104-08E0959C547D LA-104-1B18AEFD827E LA-104-1B25D8CFDEFD LA-104-DA6A4ABCE5A5 LA-104-B4F8A8D18AE8 LA-104-20A32B1CFA12 LA-104-D8BB79814359 LA-104-3C55B922928C |
| Q3328 | MM | 28 | site:gov.mm လုပ်ငန်းဆက်လက် | – |
| Q3329 | TH | 2 | site:go.th ผลการเลือกตั้ง | LA-764-743B8C02CB9E |
| Q3330 | TH | 5 | site:go.th จดทะเบียนธุรกิจ | – |
| Q3331 | TH | 6 | site:go.th คำพิพากษา | LA-764-BB6CD296B7B9 |
| Q3332 | TH | 7 | site:go.th เสถียรภาพการเงิน | – |
| Q3333 | TH | 13 | site:go.th มลพิษสิ่งแวดล้อม | – |
| Q3334 | TH | 19 | site:go.th อนุญาตก่อสร้าง | LA-764-8EF6657227D7 LA-764-2FF6657DC84B LA-764-2FA88FF19855 LA-764-DB37A1E195F9 LA-764-8B311E2F192F |
| Q3335 | TH | 22 | site:go.th รู้เท่าทันสื่อ | LA-764-9B6F50F3F791 |
| Q3336 | TH | 23 | site:go.th กฎหมาย | LA-764-C62AB6FD5C96 |
| Q3337 | VN | 5 | site:gov.vn đăng ký doanh nghiệp | – |
| Q3338 | VN | 6 | site:gov.vn bản án | LA-704-6584150D5FB1 LA-704-B4FD2D5F8173 LA-704-C3291552D52D LA-704-3C2861FA2266 |
| Q3339 | VN | 13 | site:gov.vn ô nhiễm môi trường | LA-704-560AFBECFC64 LA-704-69F1A1DEA77C LA-704-95C9A772C296 |
| Q3340 | VN | 19 | site:gov.vn cấp phép xây dựng | LA-704-6584150D5FB1 LA-704-FBC118DCA3ED |
| Q3341 | VN | 20 | site:gov.vn tổ chức sự kiện | – |
| Q3342 | VN | 21 | site:gov.vn tin giả | LA-704-E5519601BA3B LA-704-6A2F2BADB1F8 LA-704-A8D76D42AA64 LA-704-7FC2DF105AF2 LA-704-0D462E60158A |
| Q3343 | VN | 22 | site:gov.vn kỹ năng truyền thông | LA-704-F4CC53AFE6EF LA-704-F8340F948FEF LA-704-34B01AC3347F |
| Q3344 | VN | 28 | site:gov.vn liên tục kinh doanh | LA-704-E2BD2908B52E |
| Q3345 | AF | 1 | site:gov.af جلوگیری خشونت | – |
| Q3346 | AF | 3 | site:gov.af منازعات کار | – |
| Q3347 | AF | 4 | site:gov.af جرایم | – |
| Q3348 | AF | 6 | site:gov.af احکام محاکم | LA-004-0BE0D3B0C862 |
| Q3349 | AF | 8 | site:gov.af تشریفات دیپلوماتیک | – |
| Q3350 | AF | 11 | site:gov.af راه آهن | – |
| Q3351 | AF | 12 | site:gov.af زیربنا | – |
| Q3352 | AF | 13 | site:gov.af آلودگی محیط | LA-004-9B51FBCDE6FB LA-004-AC5BD0994AA4 |
| Q3353 | AF | 19 | site:gov.af جواز ساختمان | LA-004-C51F2D4E6A3A |
| Q3354 | AF | 20 | site:gov.af تجمعات | – |
| Q3355 | AF | 21 | site:gov.af اخبار جعلی | – |
| Q3356 | AF | 24 | site:gov.af سرشماری | – |
| Q3357 | AF | 26 | site:gov.af بیمه حوادث | – |
| Q3358 | AF | 27 | site:gov.af مصونیت کار | LA-004-61B7D1D2EAD8 |
| Q3359 | AF | 28 | site:gov.af تداوم فعالیت | – |
| Q3360 | BD | 3 | site:gov.bd শ্রম বিরোধ | – |
| Q3361 | BD | 5 | site:gov.bd কোম্পানি নিবন্ধন | LA-050-AEE76EAAFA50 |
| Q3362 | BD | 6 | site:gov.bd আদালতের রায় | LA-050-CE36D58EAEAC |
| Q3363 | BD | 7 | site:gov.bd আর্থিক স্থিতিশীলতা | – |
| Q3364 | BD | 8 | site:gov.bd কূটনৈতিক প্রটোকল | – |
| Q3365 | BD | 11 | site:gov.bd রেলপথ | – |
| Q3366 | BD | 12 | site:gov.bd অবকাঠামো | – |
| Q3367 | BD | 15 | site:gov.bd দুর্যোগ ব্যবস্থাপনা | LA-050-4E107765F67E LA-050-0A3FAB5EAFC7 LA-050-6714E3FEEB32 LA-050-3864110F8EB4 LA-050-74DA4284573E LA-050-19E6ABF84059 LA-050-F17FC7399CAF |
| Q3368 | BD | 19 | site:gov.bd নির্মাণ অনুমোদন | LA-050-7EDD147DA538 LA-050-D45B1B5230EA |
| Q3369 | BD | 20 | site:gov.bd জনসমাবেশ | – |
| Q3370 | BD | 22 | site:gov.bd গণমাধ্যম সাক্ষরতা | – |
| Q3371 | BD | 28 | site:gov.bd ব্যবসার ধারাবাহিকতা | – |
| Q3372 | IR | 1 | site:gov.ir پیشگیری خشونت | – |
| Q3373 | IR | 4 | site:gov.ir آمار جرایم | – |
| Q3374 | IR | 5 | site:gov.ir ثبت شرکت | – |
| Q3375 | IR | 6 | site:gov.ir آراء قضایی | – |
| Q3376 | IR | 8 | site:gov.ir تشریفات دیپلماتیک | – |
| Q3377 | IR | 10 | site:gov.ir بنادر | – |
| Q3378 | IR | 11 | site:gov.ir راه آهن | – |
| Q3379 | IR | 13 | site:gov.ir آلودگی هوا | – |
| Q3380 | IR | 19 | site:gov.ir پروانه ساختمان | – |
| Q3381 | IR | 21 | site:gov.ir اخبار جعلی | – |
| Q3382 | IR | 22 | site:gov.ir سواد رسانه | – |
| Q3383 | IR | 25 | site:gov.ir هواشناسی | – |
| Q3384 | IR | 28 | site:gov.ir تداوم کسب و کار | LA-364-3BE9DB31D68D LA-364-C34BBD417316 LA-364-C4CA1441C83C LA-364-B28D088C5028 LA-364-88AFD1EC17E8 LA-364-55E1EF4EA554 |
| Q3385 | IR | 29 | site:gov.ir ارزیابی سیل | – |
| Q3386 | NP | 1 | site:gov.np हिंसा रोकथाम | LA-524-0B4A5CD4E48A LA-524-5DC34303D4B7 |
| Q3387 | NP | 5 | site:gov.np कम्पनी दर्ता | LA-524-2F1349BEC5EF LA-524-9DD8D792F9D7 |
| Q3388 | NP | 6 | site:gov.np फैसला | – |
| Q3389 | NP | 10 | site:gov.np बन्दरगाह | – |
| Q3390 | NP | 11 | site:gov.np रेलमार्ग | – |
| Q3391 | NP | 12 | site:gov.np पूर्वाधार | – |
| Q3392 | NP | 13 | site:gov.np प्रदूषण | LA-524-92A9B30EE316 |
| Q3393 | NP | 15 | site:gov.np विपद् व्यवस्थापन | LA-524-D3BFAB4A9E13 LA-524-97F79737D3B4 LA-524-24E4C67B1ED8 LA-524-28425B3FCBD4 LA-524-9F081C3EACA1 LA-524-2C34320E656E LA-524-D4DDB4DC48E8 LA-524-ADA0840C3A10 LA-524-D58937731349 LA-524-5256A9FA36CD LA-524-E18FEA99F737 LA-524-949E0C1FAACF LA-524-1A3E67E90EBA |
| Q3394 | NP | 20 | site:gov.np कार्यक्रम अनुमति | – |
| Q3395 | NP | 23 | site:gov.np ऐन | LA-524-6FB4A611A9AD LA-524-29BAE8DFA310 |
| Q3396 | NP | 28 | site:gov.np व्यवसाय निरन्तरता | LA-524-20EB8F69AC6D LA-524-A6CBDE520311 |
| Q3397 | NP | 30 | site:gov.np कृत्रिम बुद्धिमत्ता | LA-524-6609E01CAD1B |
| Q3398 | AM | 1 | site:gov.am բռնության կանխարգելում | LA-051-43CC2CA589E9 |
| Q3399 | AM | 3 | site:gov.am աշխատանքային վեճեր | – |
| Q3400 | AM | 4 | site:gov.am հանցագործությունների վիճակագրություն | – |
| Q3401 | AM | 5 | site:gov.am իրավաբանական անձանց գրանցում | – |
| Q3402 | AM | 7 | site:gov.am ֆինանսական կայունություն | – |
| Q3403 | AM | 10 | site:gov.am նավահանգիստ | – |
| Q3404 | AM | 11 | site:gov.am երկաթուղի | – |
| Q3405 | AM | 12 | site:gov.am ենթակառուցվածքներ | LA-051-0FC03FF4DF4B |
| Q3406 | AM | 15 | site:gov.am աղետների կառավարում | LA-051-C7DDDB3279F9 |
| Q3407 | AM | 19 | site:gov.am շինարարության թույլտվություն | – |
| Q3408 | AM | 20 | site:gov.am զանգվածային միջոցառումներ | – |
| Q3409 | AM | 22 | site:gov.am մեդիագրագիտություն | – |
| Q3410 | AM | 23 | site:gov.am օրենսդրություն | LA-051-31B6633FEA56 LA-051-CF186C583818 LA-051-FACAE720E007 LA-051-509A25EFB42F |
| Q3411 | AM | 28 | site:gov.am գործունեության անընդհատություն | – |
| Q3412 | AZ | 1 | site:gov.az zorakılığın qarşısının | – |
| Q3413 | AZ | 3 | site:gov.az əmək mübahisələri | – |
| Q3414 | AZ | 5 | site:gov.az hüquqi şəxslərin qeydiyyatı | LA-031-E5EC234DEC1F LA-031-5F8CEDE25746 LA-031-679CECF90E80 |
| Q3415 | AZ | 12 | site:gov.az infrastruktur | – |
| Q3416 | AZ | 13 | site:gov.az ətraf mühitin çirklənməsi | LA-031-E6A3042D179F |
| Q3417 | AZ | 15 | site:gov.az fövqəladə hallar | LA-031-E022FFDD0CB7 LA-031-E9790D46AA75 LA-031-A38F99073C83 |
| Q3418 | AZ | 19 | site:gov.az tikintiyə icazə | LA-031-E9790D46AA75 LA-031-03A8B34ADBE9 LA-031-ACFBCF8AF031 LA-031-F38D3D2FC428 |
| Q3419 | AZ | 20 | site:gov.az kütləvi tədbirlər | – |
| Q3420 | AZ | 21 | site:gov.az dezinformasiya | LA-031-D5A67FE18E0A LA-031-EDD71D9A57D2 |
| Q3421 | AZ | 26 | site:gov.az fəlakət sığortası | – |
| Q3422 | AZ | 29 | site:gov.az daşqınların nəticələri | – |
| Q3423 | CY | 1 | site:gov.cy πρόληψη βίας | LA-196-1565D567595C LA-196-8A0527F197C6 LA-196-6B96C953907F |
| Q3424 | CY | 11 | site:gov.cy σιδηρόδρομος | – |
| Q3425 | CY | 12 | site:gov.cy ανθεκτικότητα υποδομών | – |
| Q3426 | CY | 18 | site:gov.cy πόσιμο νερό | – |
| Q3427 | CY | 20 | site:gov.cy άδεια εκδηλώσεων | – |
| Q3428 | CY | 21 | site:gov.cy παραπληροφόρηση | – |
| Q3429 | CY | 22 | site:gov.cy παιδεία στα μέσα | – |
| Q3430 | CY | 26 | site:gov.cy ασφάλιση καταστροφών | – |
| Q3431 | CY | 28 | site:gov.cy επιχειρησιακή συνέχεια | – |
| Q3432 | CY | 29 | site:gov.cy αποτίμηση καταστροφών | – |
| Q3433 | GE | 1 | site:gov.ge ძალადობის პრევენცია | LA-268-C2EF6D005C1D |
| Q3434 | GE | 2 | site:gov.ge არჩევნების შედეგები | – |
| Q3435 | GE | 8 | site:gov.ge დიპლომატიური პროტოკოლი | – |
| Q3436 | GE | 10 | site:gov.ge ნავსადგური | – |
| Q3437 | GE | 12 | site:gov.ge ინფრასტრუქტურა | LA-268-E0D0063D1F37 |
| Q3438 | GE | 15 | site:gov.ge საგანგებო სიტუაციების | – |
| Q3439 | GE | 19 | site:gov.ge მშენებლობის ნებართვა | LA-268-A0B3C496ED7A LA-268-649B7CBA391A LA-268-5E47DFF0DD4C LA-268-F626DADFDCBD LA-268-5DCECF0071D6 |
| Q3440 | GE | 20 | site:gov.ge მასობრივი ღონისძიებები | – |
| Q3441 | GE | 28 | site:gov.ge უწყვეტობის გეგმა | – |
| Q3442 | GE | 29 | site:gov.ge წყალდიდობის შეფასება | – |
| Q3443 | IL | 11 | site:gov.il רכבת | – |
| Q3444 | IL | 12 | site:gov.il תשתיות | – |
| Q3445 | IL | 13 | site:gov.il זיהום אוויר | – |
| Q3446 | IL | 19 | site:gov.il היתר בנייה | LA-376-CD50B9251A36 LA-376-4304E0999D28 LA-376-B231B623AEEB |
| Q3447 | IL | 20 | site:gov.il אירועים המוניים | – |
| Q3448 | IL | 21 | site:gov.il מידע כוזב | LA-376-2881636CAE15 |
| Q3449 | IL | 22 | site:gov.il אוריינות תקשורת | – |
| Q3450 | IL | 26 | site:gov.il ביטוח אסונות | LA-376-BC623789BF4C |
| Q3451 | IL | 28 | site:gov.il רציפות תפקודית | LA-376-C079B1291764 LA-376-1D1B6443119F |
| Q3452 | IL | 29 | site:gov.il הפקת לקחים אסון | LA-376-0C6210BB0046 |
| Q3453 | TR | 3 | site:gov.tr iş uyuşmazlıkları | – |
| Q3454 | TR | 4 | site:gov.tr suç istatistikleri | – |
| Q3455 | TR | 5 | site:gov.tr ticaret sicili | LA-792-CF6FC80267B2 |
| Q3456 | TR | 6 | site:gov.tr mahkeme kararları | – |
| Q3457 | TR | 12 | site:gov.tr altyapı dayanıklılığı | – |
| Q3458 | TR | 13 | site:gov.tr çevre kirliliği | – |
| Q3459 | TR | 20 | site:gov.tr etkinlik izni | LA-792-669EB607F6FD |
| Q3460 | TR | 22 | site:gov.tr medya okuryazarlığı | LA-792-6A17E66554C6 LA-792-FBB91B6EECF7 LA-792-D95579CD59EE LA-792-E8604C122AF1 LA-792-DEC2990DEE03 |
| Q3461 | BG | 1 | site:government.bg превенция насилието | LA-100-E6FB528ED476 LA-100-A7BA4680CEC4 LA-100-AD02F06FF834 LA-100-0096434E98F1 |
| Q3462 | BG | 4 | site:government.bg статистика престъпност | – |
| Q3463 | BG | 5 | site:government.bg търговски регистър | – |
| Q3464 | BG | 7 | site:government.bg финансова стабилност | LA-100-754F9EB80144 |
| Q3465 | BG | 11 | site:government.bg железопътен транспорт | LA-100-E6A7428D346D LA-100-30BC6DA69E72 |
| Q3466 | BG | 12 | site:government.bg устойчивост инфраструктура | – |
| Q3467 | BG | 15 | site:government.bg защита бедствия | LA-100-1D2CAB11B649 LA-100-14D9BB4DF801 LA-100-E0C22F98611E |
| Q3468 | BG | 16 | site:government.bg съобщения | LA-100-47D44DEDC383 |
| Q3469 | BG | 17 | site:government.bg външна търговия | LA-100-730B22A44030 |
| Q3470 | BG | 18 | site:government.bg питейна вода | LA-100-0B4EB53A6833 LA-100-6602E0A56749 |
| Q3471 | BG | 19 | site:government.bg разрешение строеж | – |
| Q3472 | BG | 20 | site:government.bg масови мероприятия | LA-100-6257FD215433 |
| Q3473 | BG | 21 | site:government.bg дезинформация | LA-100-46EBC2048EA4 LA-100-BB32DB15A011 LA-100-B727FFF709FD |
| Q3474 | BG | 22 | site:government.bg медийна грамотност | LA-100-9D6EB038D2BA LA-100-DE6CCC4BC65C LA-100-4500884D4D80 |
| Q3475 | BG | 24 | site:government.bg преброяване | – |
| Q3476 | BG | 28 | site:government.bg непрекъсваемост дейността | – |
| Q3477 | CZ | 1 | site:gov.cz prevence násilí | LA-203-46753ECB7707 LA-203-B6E2F222C003 |
| Q3478 | CZ | 5 | site:gov.cz obchodní rejstřík | LA-203-B2D163415436 LA-203-3A8DD2620E7B |
| Q3479 | CZ | 11 | site:gov.cz železniční doprava | – |
| Q3480 | CZ | 12 | site:gov.cz odolnost infrastruktury | LA-203-2A40DB221B15 |
| Q3481 | CZ | 13 | site:gov.cz znečištění | – |
| Q3482 | CZ | 15 | site:gov.cz krizové řízení | LA-203-20C9C88DE410 LA-203-39D3BAE38D00 LA-203-5DD63ADB0C80 LA-203-320EFFA970CC LA-203-EACFAFD0E877 LA-203-1585F6BFE7A4 |
| Q3483 | CZ | 18 | site:gov.cz pitná voda | – |
| Q3484 | CZ | 19 | site:gov.cz stavební povolení | LA-203-B50103B31EC3 LA-203-F1A44A8A3C47 |
| Q3485 | CZ | 20 | site:gov.cz bezpečnost akcí | – |
| Q3486 | CZ | 21 | site:gov.cz dezinformace | LA-203-E75FFEC39E6E LA-203-6DC74C94E3C3 |
| Q3487 | CZ | 22 | site:gov.cz mediální gramotnost | LA-203-F6F956D0C827 |
| Q3488 | CZ | 26 | site:gov.cz pojištění povodně | – |
| Q3489 | CZ | 28 | site:gov.cz kontinuita činností | LA-203-77A34FE6C460 |
| Q3490 | CZ | 29 | site:gov.cz vyhodnocení povodní | – |
| Q3491 | HU | 1 | site:gov.hu erőszak megelőzés | – |
| Q3492 | HU | 4 | site:gov.hu bűnügyi statisztika | – |
| Q3493 | HU | 7 | site:gov.hu pénzügyi stabilitás | – |
| Q3494 | HU | 8 | site:gov.hu diplomáciai protokoll | – |
| Q3495 | HU | 11 | site:gov.hu vasúti közlekedés | – |
| Q3496 | HU | 12 | site:gov.hu infrastruktúra | – |
| Q3497 | HU | 13 | site:gov.hu környezetszennyezés | – |
| Q3498 | HU | 15 | site:gov.hu katasztrófavédelem | – |
| Q3499 | HU | 20 | site:gov.hu rendezvénybiztonság | – |
| Q3500 | HU | 21 | site:gov.hu dezinformáció | – |
| Q3501 | HU | 22 | site:gov.hu médiatudatosság | – |
| Q3502 | HU | 24 | site:gov.hu népszámlálás | LA-348-57DC2E33AEB8 LA-348-C25298536637 |
| Q3503 | HU | 25 | site:gov.hu meteorológia | – |
| Q3504 | HU | 26 | site:gov.hu árvízbiztosítás | – |
| Q3505 | HU | 28 | site:gov.hu üzletmenet folytonosság | LA-348-F808001A3F38 LA-348-359ED29C2DD4 LA-348-9DC201E1B285 |
| Q3506 | HU | 29 | site:gov.hu árvíz tapasztalatok | – |
| Q3507 | PL | 1 | site:gov.pl przeciwdziałanie przemocy | LA-616-5621FEF9F00A LA-616-2EEAD0BE794E LA-616-0B2B669F88E0 LA-616-0CC5389E78E8 LA-616-A0D9820417AA |
| Q3508 | PL | 5 | site:gov.pl rejestr przedsiębiorców | – |
| Q3509 | PL | 7 | site:gov.pl stabilność finansowa | – |
| Q3510 | PL | 12 | site:gov.pl odporność infrastruktury | LA-616-D3996C57171B |
| Q3511 | PL | 13 | site:gov.pl monitoring środowiska | – |
| Q3512 | PL | 15 | site:gov.pl zarządzanie kryzysowe | LA-616-6983D424DAA3 LA-616-3EAE68009C50 LA-616-71A74759F89E |
| Q3513 | PL | 19 | site:gov.pl pozwolenie budowę | LA-616-6B6CC6C768CE LA-616-849C04A37DAB LA-616-F0DD224F077F |
| Q3514 | PL | 22 | site:gov.pl edukacja medialna | – |
| Q3515 | PL | 25 | site:gov.pl meteorologia | – |
| Q3516 | PL | 26 | site:gov.pl ubezpieczenia powodziowe | LA-616-ECD0D96FC1EB |
| Q3517 | PL | 28 | site:gov.pl ciągłość działania | LA-616-EFE8A9E1236C LA-616-83D8FE23ABDA LA-616-C0FA05404A37 LA-616-4D5F379E6E14 |
| Q3518 | MD | 1 | site:gov.md prevenirea violenței | LA-498-FAD4870C9D72 LA-498-E38AED23F229 LA-498-7C09A51A0327 LA-498-08D062867B6E LA-498-3AD0B177F8C1 LA-498-4586E306653B LA-498-FB3B84D3E149 LA-498-47F9DA836C86 LA-498-FB0649D7FA02 LA-498-7BBDE32BAF0B LA-498-B817B74928FC |
| Q3519 | MD | 2 | site:gov.md rezultate alegeri | – |
| Q3520 | MD | 3 | site:gov.md conflicte muncă | – |
| Q3521 | MD | 5 | site:gov.md registrul întreprinderilor | – |
| Q3522 | MD | 7 | site:gov.md stabilitate financiară | – |
| Q3523 | MD | 13 | site:gov.md poluare | LA-498-0C5B56905EE1 LA-498-DC501B74A06B |
| Q3524 | MD | 19 | site:gov.md autorizație construire | LA-498-EBEF1DED66D7 LA-498-879E86DE89D5 LA-498-4AB2AD4A2400 |
| Q3525 | MD | 20 | site:gov.md evenimente publice | – |
| Q3526 | MD | 21 | site:gov.md dezinformare | LA-498-B45EB507890E LA-498-3FB8751CE7D5 LA-498-0B217D0D8DC3 |
| Q3527 | MD | 28 | site:gov.md continuitatea activității | LA-498-F6EE47286E68 LA-498-B440F9E62B07 LA-498-FE48B2DC9648 LA-498-5447F92AC3D3 |
| Q3528 | RO | 5 | site:gov.ro registrul comerțului | LA-642-0D4BD80EF864 LA-642-9F6A0D33BED4 |
| Q3529 | RO | 8 | site:gov.ro protocol diplomatic | – |
| Q3530 | RO | 10 | site:gov.ro autoritate portuară | – |
| Q3531 | RO | 11 | site:gov.ro transport feroviar | LA-642-FA2042850954 |
| Q3532 | RO | 12 | site:gov.ro reziliența infrastructurii | LA-642-1666EC0B396A LA-642-DEB73B4F2C76 |
| Q3533 | RO | 13 | site:gov.ro poluare | – |
| Q3534 | RO | 20 | site:gov.ro autorizare evenimente | LA-642-69118775E61A |
| Q3535 | RO | 21 | site:gov.ro dezinformare | LA-642-31458E99706B LA-642-D5B7A4D2CD8A |
| Q3536 | RO | 23 | site:gov.ro legislație | LA-642-1ED82F5FA619 LA-642-24B86033F2A0 LA-642-3DBF2A325AA5 LA-642-5D11626646EB LA-642-B28E3913A40B |
| Q3537 | RO | 28 | site:gov.ro continuitatea activității | LA-642-E5BE3A7ED2A4 |
| Q3538 | SK | 1 | site:gov.sk prevencia násilia | LA-703-C557239CD03F LA-703-F687E4FE5940 |
| Q3539 | SK | 4 | site:gov.sk kriminalita | – |
| Q3540 | SK | 8 | site:gov.sk diplomatický protokol | – |
| Q3541 | SK | 11 | site:gov.sk železničná doprava | LA-703-57891B48C549 |
| Q3542 | SK | 13 | site:gov.sk znečistenie | – |
| Q3543 | SK | 15 | site:gov.sk civilná ochrana | LA-703-82749182A7D7 |
| Q3544 | SK | 16 | site:gov.sk telekomunikácie | – |
| Q3545 | SK | 19 | site:gov.sk stavebné povolenie | – |
| Q3546 | SK | 20 | site:gov.sk verejné podujatia | – |
| Q3547 | SK | 21 | site:gov.sk dezinformácie | LA-703-B899687DA08E |
| Q3548 | SK | 22 | site:gov.sk mediálna gramotnosť | LA-703-1390F4A065E0 LA-703-B3AAAE6AFF54 |
| Q3549 | SK | 25 | site:gov.sk meteorológia | – |
| Q3550 | SK | 26 | site:gov.sk poistenie povodne | – |
| Q3551 | SK | 28 | site:gov.sk kontinuita činností | LA-703-3DA29828D948 |
| Q3552 | SK | 29 | site:gov.sk vyhodnotenie povodní | – |
| Q3553 | UA | 1 | site:gov.ua запобігання насильству | LA-804-FF3CFD81A8AF LA-804-B328EDBF331C LA-804-82EC4F868517 LA-804-07248A6A490E |
| Q3554 | UA | 4 | site:gov.ua статистика злочинності | – |
| Q3555 | UA | 5 | site:gov.ua реєстр підприємств | – |
| Q3556 | UA | 8 | site:gov.ua дипломатичний протокол | LA-804-F75300BE7484 LA-804-29F79929EF66 LA-804-E2272FCB50A4 LA-804-D35766E1AC9E |
| Q3557 | UA | 10 | site:gov.ua морський порт | – |
| Q3558 | UA | 20 | site:gov.ua масові заходи | – |
| Q3559 | UA | 26 | site:gov.ua страхування ризиків | LA-804-1DB023097A27 |
| Q3560 | UA | 29 | site:gov.ua оцінка наслідків повені | – |
| Q3561 | EE | 1 | site:riik.ee vägivalla ennetamine | – |
| Q3562 | EE | 4 | site:riik.ee kuritegevus | – |
| Q3563 | EE | 5 | site:riik.ee äriregister | LA-233-3BDCB12F8F20 LA-233-F83B3F1325D4 |
| Q3564 | EE | 8 | site:riik.ee diplomaatiline protokoll | – |
| Q3565 | EE | 10 | site:riik.ee sadam | – |
| Q3566 | EE | 11 | site:riik.ee raudtee | – |
| Q3567 | EE | 12 | site:riik.ee taristu | – |
| Q3568 | EE | 13 | site:riik.ee keskkonnaseire | – |
| Q3569 | EE | 15 | site:riik.ee kriisireguleerimine | LA-233-7BA2F6B07BF2 LA-233-6086DA5498F6 |
| Q3570 | EE | 16 | site:riik.ee side | – |
| Q3571 | EE | 19 | site:riik.ee ehitusluba | – |
| Q3572 | EE | 20 | site:riik.ee avalik üritus | – |
| Q3573 | EE | 21 | site:riik.ee desinformatsioon | – |
| Q3574 | EE | 22 | site:riik.ee meediapädevus | – |
| Q3575 | EE | 25 | site:riik.ee ilmateenistus | LA-233-0D7EA2CDB189 LA-233-B7E93D3822E4 |
| Q3576 | EE | 28 | site:riik.ee toimepidevus | – |
| Q3577 | EE | 29 | site:riik.ee üleujutuse tagajärjed | – |
| Q3578 | FI | 1 | site:fi väkivallan ehkäisy | LA-246-3E30E30031E6 |
| Q3579 | FI | 5 | site:fi kaupparekisteri | – |
| Q3580 | FI | 7 | site:fi rahoitusvakaus | – |
| Q3581 | FI | 8 | site:fi diplomaattinen protokolla | – |
| Q3582 | FI | 11 | site:fi rautatieliikenne | LA-246-8B39109A5E36 |
| Q3583 | FI | 12 | site:fi infrastruktuuri | – |
| Q3584 | FI | 13 | site:fi ympäristön seuranta | LA-246-81732AD488D4 |
| Q3585 | FI | 16 | site:fi tietoliikenne | – |
| Q3586 | FI | 18 | site:fi talousvesi | – |
| Q3587 | FI | 20 | site:fi yleisötilaisuus | LA-246-F54B33B53E3A LA-246-193D54339860 LA-246-D5CEBBDF811E LA-246-C69E9C4B1713 LA-246-F132BFF166AB LA-246-997C6F007E17 |
| Q3588 | FI | 21 | site:fi disinformaatio | – |
| Q3589 | FI | 22 | site:fi medialukutaito | – |
| Q3590 | FI | 24 | site:fi väestönlaskenta | – |
| Q3591 | FI | 26 | site:fi tulvavakuutus | – |
| Q3592 | FI | 28 | site:fi jatkuvuudenhallinta | LA-246-E786DBF7EDD7 LA-246-2FC7E61408FC |
| Q3593 | FI | 29 | site:fi tulva arviointi | – |
| Q3594 | IS | 1 | site:is ofbeldisvarnir | LA-352-4BB25686B6F5 |
| Q3595 | IS | 2 | site:is kosningar | – |
| Q3596 | IS | 4 | site:is afbrot | – |
| Q3597 | IS | 5 | site:is fyrirtækjaskrá | – |
| Q3598 | IS | 6 | site:is dómar | – |
| Q3599 | IS | 7 | site:is fjármálastöðugleiki | – |
| Q3600 | IS | 10 | site:is hafnir | LA-352-7CE168E8D8C8 |
| Q3601 | IS | 11 | site:is járnbrautir | – |
| Q3602 | IS | 13 | site:is mengun | – |
| Q3603 | IS | 16 | site:is fjarskipti | – |
| Q3604 | IS | 18 | site:is neysluvatn | LA-352-E5551CA3F5CC |
| Q3605 | IS | 19 | site:is byggingarleyfi | LA-352-C1949FCF2082 LA-352-69E744B48205 LA-352-6A6AA09CEDE5 |
| Q3606 | IS | 20 | site:is skemmtanaleyfi | – |
| Q3607 | IS | 21 | site:is upplýsingaóreiða | – |
| Q3608 | IS | 22 | site:is fjölmiðlalæsi | – |
| Q3609 | IS | 25 | site:is veður | – |
| Q3610 | IS | 28 | site:is viðbragðsáætlun | LA-352-914B761E630E |
| Q3611 | IS | 29 | site:is mat náttúruhamfara | – |
| Q3612 | LV | 1 | site:gov.lv vardarbības novēršana | LA-428-2287FEF05277 LA-428-6C1AEA6844A9 LA-428-702E66DED05B LA-428-6F3D2BC65BF0 |
| Q3613 | LV | 5 | site:gov.lv uzņēmumu reģistrs | LA-428-264C1EE26363 LA-428-B74C65FD3C29 LA-428-037BFD28B993 LA-428-69B0F40EAAF6 |
| Q3614 | LV | 12 | site:gov.lv infrastruktūra | – |
| Q3615 | LV | 13 | site:gov.lv piesārņojums | – |
| Q3616 | LV | 18 | site:gov.lv dzeramais ūdens | LA-428-977BE97AE116 |
| Q3617 | LV | 19 | site:gov.lv būvatļauja | LA-428-E71D5C168394 LA-428-25ABC26202D7 |
| Q3618 | LV | 20 | site:gov.lv publisku pasākumu | – |
| Q3619 | LV | 23 | site:gov.lv likumi | LA-428-B72ECB23C512 LA-428-EB135C72C7F5 |
| Q3620 | LV | 26 | site:gov.lv apdrošināšana | – |
| Q3621 | LV | 28 | site:gov.lv darbības nepārtrauktība | LA-428-1AB78CA091A4 |
| Q3622 | LV | 29 | site:gov.lv plūdu sekas | – |
| Q3623 | LT | 1 | site:lrv.lt smurto prevencija | LA-440-BB2539912EFE LA-440-BA12FF306ABC LA-440-2D355504090D LA-440-329E166F32CA LA-440-1E1EE8D1813F LA-440-65A225B41DE1 LA-440-71FB3A1B9B44 LA-440-927AD46B1B3A |
| Q3624 | LT | 4 | site:lrv.lt nusikalstamumas | – |
| Q3625 | LT | 7 | site:lrv.lt finansinis stabilumas | – |
| Q3626 | LT | 10 | site:lrv.lt uostas | – |
| Q3627 | LT | 11 | site:lrv.lt geležinkeliai | LA-440-FBC193BC305C LA-440-66A16726E49F |
| Q3628 | LT | 12 | site:lrv.lt infrastruktūra | – |
| Q3629 | LT | 13 | site:lrv.lt tarša | – |
| Q3630 | LT | 15 | site:lrv.lt civilinė sauga | LA-440-7199FA75585A LA-440-3D3A7236565E LA-440-553B51E7B679 LA-440-75B705882DF6 LA-440-C6623A294221 LA-440-0615B6EB8D98 LA-440-EA1F6CEBB152 LA-440-1B41FB4B4250 |
| Q3631 | LT | 16 | site:lrv.lt ryšiai | – |
| Q3632 | LT | 19 | site:lrv.lt statybos leidimas | LA-440-63EB7F1EC784 |
| Q3633 | LT | 20 | site:lrv.lt renginių leidimai | LA-440-63EB7F1EC784 LA-440-89378CF1EF4E LA-440-ED3708C4BE7E LA-440-7FA61280052B LA-440-6404F8C3E34E LA-440-5155C7DC4193 LA-440-8387EB7AE694 LA-440-DD362A254F8A LA-440-D9884F725883 |
| Q3634 | LT | 21 | site:lrv.lt dezinformacija | – |
| Q3635 | LT | 22 | site:lrv.lt medijų raštingumas | LA-440-43FAFAFDBE86 LA-440-0CEF54FEFCB2 |
| Q3636 | LT | 28 | site:lrv.lt veiklos tęstinumas | – |
| Q3637 | LT | 29 | site:lrv.lt potvynio padariniai | – |
| Q3638 | AL | 1 | site:gov.al parandalimi dhunës | LA-008-45ADB3EBEFB4 LA-008-E3CE96F4F47F |
| Q3639 | AL | 8 | site:gov.al protokolli diplomatik | LA-008-65B7EA9D7F40 LA-008-A219BDC500FC LA-008-3EF578AF152B |
| Q3640 | AL | 10 | site:gov.al porti | – |
| Q3641 | AL | 20 | site:gov.al leje aktivitetesh | – |
| Q3642 | AL | 21 | site:gov.al dezinformimi | – |
| Q3643 | AL | 26 | site:gov.al sigurimi fatkeqësive | – |
| Q3644 | AL | 29 | site:gov.al vlerësimi dëmeve | – |
| Q3645 | AD | 1 | site:govern.ad prevenció violència | LA-020-504F401B3299 LA-020-60ABB2FEA5D4 LA-020-FE6DB7C52F02 |
| Q3646 | AD | 2 | site:govern.ad eleccions | – |
| Q3647 | AD | 3 | site:govern.ad conflictes laborals | – |
| Q3648 | AD | 5 | site:govern.ad registre societats | LA-020-00F672C82277 |
| Q3649 | AD | 6 | site:govern.ad jurisprudència | – |
| Q3650 | AD | 7 | site:govern.ad estabilitat financera | LA-020-4B4784059DD5 |
| Q3651 | AD | 8 | site:govern.ad protocol diplomàtic | LA-020-78C618551C0E |
| Q3652 | AD | 11 | site:govern.ad ferrocarril | – |
| Q3653 | AD | 12 | site:govern.ad infraestructures | LA-020-A15B479A971C LA-020-85DF9E9A0B00 LA-020-12DA44E16435 |
| Q3654 | AD | 13 | site:govern.ad contaminació | – |
| Q3655 | AD | 15 | site:govern.ad protecció civil | LA-020-2F94918562DA LA-020-C9EC46700248 LA-020-2ACE11879896 LA-020-C76E4FE852E8 |
| Q3656 | AD | 18 | site:govern.ad aigua potable | – |
| Q3657 | AD | 19 | site:govern.ad llicència obres | – |
| Q3658 | AD | 20 | site:govern.ad autorització esdeveniments | LA-020-0AA93BF53687 LA-020-E153CC978FF3 LA-020-1E88FA22BEC2 |
| Q3659 | AD | 21 | site:govern.ad desinformació | – |
| Q3660 | AD | 22 | site:govern.ad alfabetització mediàtica | LA-020-B66D5F6C7F79 |
| Q3661 | AD | 23 | site:govern.ad legislació | LA-020-E60DF954A67D LA-020-D262A2A3C8D5 LA-020-EE3B02C28B66 LA-020-8F34D96C7234 LA-020-5CB15BF5DE1C LA-020-8DA1541E71EF |
| Q3662 | AD | 25 | site:govern.ad meteorologia | – |
| Q3663 | AD | 26 | site:govern.ad assegurances | – |
| Q3664 | AD | 28 | site:govern.ad continuïtat activitat | – |
| Q3665 | AD | 29 | site:govern.ad avaluació inundacions | – |
| Q3666 | BA | 1 | site:gov.ba prevencija nasilja | LA-070-92CEC9552372 LA-070-FB8EAD31A74A LA-070-0B61DFC8642C |
| Q3667 | BA | 3 | site:gov.ba radni sporovi | – |
| Q3668 | BA | 4 | site:gov.ba kriminalitet | LA-070-1517A0FF84D8 |
| Q3669 | BA | 5 | site:gov.ba registar preduzeća | – |
| Q3670 | BA | 8 | site:gov.ba diplomatski protokol | LA-070-F4347330DDAD LA-070-3F436600D306 |
| Q3671 | BA | 10 | site:gov.ba luka | – |
| Q3672 | BA | 12 | site:gov.ba infrastruktura | LA-070-C057A7B19DA9 |
| Q3673 | BA | 15 | site:gov.ba civilna zaštita | LA-070-0DB98D9D2D4E LA-070-704175E0256B LA-070-838EE713A2BF LA-070-F181ACDB7CCC LA-070-04A513716555 |
| Q3674 | BA | 18 | site:gov.ba voda piće | LA-070-0CD29F0ED2F8 |
| Q3675 | BA | 19 | site:gov.ba građevinska dozvola | – |
| Q3676 | BA | 20 | site:gov.ba javna okupljanja | – |
| Q3677 | BA | 21 | site:gov.ba dezinformacije | – |
| Q3678 | BA | 22 | site:gov.ba medijska pismenost | LA-070-D2FFC407F3B5 LA-070-DC6EA04A69B5 LA-070-CA412286D8CF LA-070-B24D5E39EC25 |
| Q3679 | BA | 23 | site:gov.ba zakoni | LA-070-E1E23288DF04 LA-070-21244D7D9FC3 LA-070-A7BCE01C14B8 |
| Q3680 | BA | 24 | site:gov.ba popis stanovništva | – |
| Q3681 | BA | 26 | site:gov.ba osiguranje | – |
| Q3682 | BA | 28 | site:gov.ba kontinuitet poslovanja | LA-070-71F83E5AF6EE LA-070-DC5B77AF4BFE LA-070-879609389D91 |
| Q3683 | BA | 29 | site:gov.ba procjena štete | – |
| Q3684 | HR | 1 | site:gov.hr prevencija nasilja | LA-191-1350BA85110F LA-191-0DB449A419A0 |
| Q3685 | HR | 4 | site:gov.hr kriminalitet | – |
| Q3686 | HR | 5 | site:gov.hr sudski registar | LA-191-D06FB192C5FE LA-191-C2CC1A553EC3 |
| Q3687 | HR | 6 | site:gov.hr sudska praksa | LA-191-34E046F0281C LA-191-654FEAD91368 |
| Q3688 | HR | 10 | site:gov.hr lučka uprava | LA-191-B098C52AD35C LA-191-05A5C7B4E477 |
| Q3689 | HR | 12 | site:gov.hr otpornost infrastrukture | LA-191-A1CB9520490F LA-191-A4E568471108 |
| Q3690 | HR | 13 | site:gov.hr onečišćenje | LA-191-0F3FA03B1736 LA-191-9F63E8C80B51 |
| Q3691 | HR | 16 | site:gov.hr telekomunikacije | – |
| Q3692 | HR | 20 | site:gov.hr javna okupljanja | – |
| Q3693 | HR | 21 | site:gov.hr dezinformacije | – |
| Q3694 | HR | 22 | site:gov.hr medijska pismenost | LA-191-22F7A58585E9 LA-191-9ECFE9401E78 |
| Q3695 | HR | 26 | site:gov.hr osiguranje | – |
| Q3696 | HR | 28 | site:gov.hr kontinuitet poslovanja | LA-191-3E0B7C5D7D28 |
| Q3697 | HR | 29 | site:gov.hr procjena štete | – |
| Q3698 | GR | 1 | site:gov.gr πρόληψη βίας | LA-300-5BEA003B4E73 LA-300-FB00614411AD LA-300-EAE7BC529681 LA-300-24839617C52E |
| Q3699 | GR | 4 | site:gov.gr εγκληματικότητα | LA-300-E3508EED93C5 |
| Q3700 | GR | 5 | site:gov.gr μητρώο επιχειρήσεων | LA-300-5742F63FA5BE |
| Q3701 | GR | 6 | site:gov.gr νομολογία | – |
| Q3702 | GR | 7 | site:gov.gr χρηματοπιστωτική σταθερότητα | – |
| Q3703 | GR | 8 | site:gov.gr διπλωματικό πρωτόκολλο | – |
| Q3704 | GR | 11 | site:gov.gr σιδηρόδρομος | LA-300-7F4EC8AAE873 |
| Q3705 | GR | 12 | site:gov.gr ανθεκτικότητα υποδομών | LA-300-82A71861C107 |
| Q3706 | GR | 13 | site:gov.gr ρύπανση | LA-300-14894EE432B5 |
| Q3707 | GR | 20 | site:gov.gr άδεια εκδηλώσεων | – |
| Q3708 | GR | 21 | site:gov.gr παραπληροφόρηση | LA-300-4BB99EDA8518 LA-300-F5F6F6B85C1D LA-300-A11DD210D80A |
| Q3709 | GR | 22 | site:gov.gr γραμματισμός μέσα | LA-300-611CFA98BA03 |
| Q3710 | GR | 24 | site:gov.gr απογραφή | – |
| Q3711 | GR | 25 | site:gov.gr μετεωρολογία | – |
| Q3712 | GR | 26 | site:gov.gr ασφάλιση καταστροφών | LA-300-C16980AEFF00 LA-300-12009144A5F7 |
| Q3713 | GR | 28 | site:gov.gr επιχειρησιακή συνέχεια | LA-300-A35E4B435C72 LA-300-E3C4B8285111 |
| Q3714 | GR | 29 | site:gov.gr αποτίμηση καταστροφών | – |
| Q3715 | ME | 2 | site:gov.me izbori | – |
| Q3716 | ME | 4 | site:gov.me kriminalitet | – |
| Q3717 | ME | 5 | site:gov.me registar privrednih | LA-499-552135FF780E LA-499-AEE03D850255 LA-499-CF6947F378DA |
| Q3718 | ME | 7 | site:gov.me finansijska stabilnost | LA-499-BF6B973CFCF7 |
| Q3719 | ME | 11 | site:gov.me željeznica | LA-499-E0CC8B9C066C |
| Q3720 | ME | 12 | site:gov.me infrastruktura | LA-499-6C7BA28B15A7 |
| Q3721 | ME | 13 | site:gov.me zagađenje | – |
| Q3722 | ME | 19 | site:gov.me građevinska dozvola | LA-499-BE49FE0DC1AA LA-499-9BF9E825501B LA-499-81A851039C28 |
| Q3723 | ME | 20 | site:gov.me javna okupljanja | – |
| Q3724 | ME | 21 | site:gov.me dezinformacije | LA-499-E04064B587BD |
| Q3725 | ME | 24 | site:gov.me popis stanovništva | LA-499-6E8F7F9C79EC |
| Q3726 | ME | 28 | site:gov.me kontinuitet poslovanja | – |
| Q3727 | ME | 29 | site:gov.me procjena štete | – |
| Q3728 | MK | 1 | site:gov.mk спречување насилство | LA-807-AF8457DC9475 LA-807-9989EF8D35B3 LA-807-F54B70E3E75F LA-807-FBBCE9925657 LA-807-0E134CF6436A LA-807-DEA64DCD52C4 LA-807-A16A6DE031D5 |
| Q3729 | MK | 3 | site:gov.mk работни спорови | – |
| Q3730 | MK | 4 | site:gov.mk криминал | – |
| Q3731 | MK | 5 | site:gov.mk централен регистар | LA-807-86EC94A6BA02 |
| Q3732 | MK | 8 | site:gov.mk дипломатски протокол | LA-807-C2EDBB23B2F6 LA-807-CD49F51E0324 |
| Q3733 | MK | 11 | site:gov.mk железница | – |
| Q3734 | MK | 12 | site:gov.mk инфраструктура | LA-807-841F57A8AA1F LA-807-F1C431D7B758 LA-807-4AC9A0257100 LA-807-375755C0DB00 LA-807-CEE83D3AA05E LA-807-DD5D2E1289B3 |
| Q3735 | MK | 13 | site:gov.mk загадување | – |
| Q3736 | MK | 19 | site:gov.mk одобрение градење | LA-807-BC5897616CF7 |
| Q3737 | MK | 20 | site:gov.mk јавни собири | – |
| Q3738 | MK | 22 | site:gov.mk медиумска писменост | LA-807-3982118FFF14 LA-807-336D1420E2F0 |
| Q3739 | MK | 26 | site:gov.mk осигурување | – |
| Q3740 | MK | 30 | site:gov.mk вештачка интелигенција | LA-807-87FB75670815 LA-807-19BDAD1FC4B5 LA-807-58A6E726AA7A LA-807-98AAFC821BA0 LA-807-12B681F9F122 LA-807-DB6A8FA22AE3 LA-807-587517F370B0 |
| Q3741 | RS | 1 | site:gov.rs превенција насиља | LA-688-A6888B2911FE LA-688-BB8F6EA44DF3 |
| Q3742 | RS | 4 | site:gov.rs криминал | LA-688-A6888B2911FE LA-688-BB8F6EA44DF3 |
| Q3743 | RS | 5 | site:gov.rs регистар привредних | LA-688-6BF86287F0CB |
| Q3744 | RS | 7 | site:gov.rs финансијска стабилност | – |
| Q3745 | RS | 12 | site:gov.rs инфраструктура | LA-688-5032D64444CD |
| Q3746 | RS | 18 | site:gov.rs вода пиће | – |
| Q3747 | RS | 19 | site:gov.rs грађевинска дозвола | LA-688-5032D64444CD LA-688-29E472FAAD4A |
| Q3748 | RS | 20 | site:gov.rs јавна окупљања | – |
| Q3749 | RS | 21 | site:gov.rs дезинформације | – |
| Q3750 | RS | 22 | site:gov.rs медијска писменост | LA-688-F84A3C7BF19D LA-688-B14D56518633 LA-688-410D81D610F7 |
| Q3751 | RS | 25 | site:gov.rs метеорологија | – |
| Q3752 | RS | 26 | site:gov.rs осигурање | – |
| Q3753 | RS | 28 | site:gov.rs континуитет пословања | – |
| Q3754 | SI | 1 | site:gov.si preprečevanje nasilja | LA-705-30EDD1BB5FEC LA-705-F422DDE2AE96 LA-705-8A01C54BBE87 LA-705-51C4C0AD40B4 |
| Q3755 | SI | 7 | site:gov.si finančna stabilnost | – |
| Q3756 | SI | 12 | site:gov.si infrastruktura | – |
| Q3757 | SI | 19 | site:gov.si gradbeno dovoljenje | LA-705-3C3F9B5544A0 |
| Q3758 | SI | 20 | site:gov.si javne prireditve | – |
| Q3759 | SI | 22 | site:gov.si medijska pismenost | LA-705-C1B1100992C2 |
| Q3760 | SI | 26 | site:gov.si zavarovanje | – |
| Q3761 | SI | 28 | site:gov.si neprekinjeno poslovanje | – |
| Q3762 | SI | 29 | site:gov.si ocena škode | – |

### Country follow-up 2026-12-12-W03

PR #1443 was synchronized with 6f6400102d760d077b77d168bca184d479ce8fae after PRs #1440 and #1442 advanced development during validation. Source rows and counts are unchanged. Automatic merge paused under SAL-D140. Verify owner approval and refreshed checks in the PR history.

W03 screened the 5,817 gaps from W02 across 248 countries and areas and all 30 disciplines. 2,055 combinations returned a specific lead, 1,495 more returned only statistical context and 2,267 returned neither. 3,762 still need a specific lead. With W02, 3,678 of 7,440 combinations have mapped leads. All require human verification.

3,789 distinct candidate addresses (3,651 indexed links, 107 catalog documents, 9 travel pages and 22 shared series). The register moves from 3,377 to 7,166 distinct addresses and from 3,335 to 7,124 IDs on merge. No existing entry changed, superseded or newly classified unavailable. PR #1437 merged at 8348dcf5e3ce00e9b350fd905219693cfd015fe5. W03 continues that search with the weekly clock unchanged. Scope covers all 193 UN members and 55 additional areas. No private work or protected files queried.

For each W02 gap, quote the search name in the matrix below, add a space and the D phrase, then a space and the applicable language supplement if present. Individual searches were followed by groups of up to four for one area. Results can be pooled and uneven. Retried throttled batches. Used topic, country name, host and URL filters. An empty screen does not prove absence. Metadata can misclassify jurisdictions and disciplines. Deduplication used normalized host, path, selected parameters, document identifier and title where available. Reused 23 prior matches and 237 repeated matches. Content equivalence, all redirects, local authority and current availability remain unverified.

For each WDS phrase use https://search.worldbank.org/api/v3/wds?format=json&display_title=PHRASE&rows=300&fl=docdt,count,display_title,url&lang_exact=English with URL encoding. Filter for matching jurisdiction and title. For DATA use exact DX-INT routes in the register with matching country codes and nonempty observations, retaining the latest available year. ILOSTAT uses totals where applicable. A series counts once regardless of countries. Two unusable indicator lookups were corrected using publisher metadata.

| D | Search phrase | WDS phrase | Searched | Specific | Context only | Neither |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | community violence prevention strategy ministry public safety report | violence prevention | 227 | 40 | 68 | 119 |
| 2 | election commission electoral authority results parliament | political economy | 196 | 117 | 49 | 30 |
| 3 | labour industrial disputes strikes statistics ILO collective bargaining | labor market institutions | 186 | 45 | 52 | 89 |
| 4 | national police crime statistical yearbook justice ministry | crime and violence | 214 | 56 | 111 | 47 |
| 5 | official company register commercial registry businesses | business registration | 210 | 34 | 121 | 55 |
| 6 | judicial decisions case law court judgments legal database | judicial reform | 172 | 68 | 75 | 29 |
| 7 | central bank annual financial stability review banking supervision | financial stability | 194 | 78 | 55 | 61 |
| 8 | ministry foreign affairs diplomatic protocol handbook embassies | diplomacy | 229 | 57 | 0 | 172 |
| 9 | travel guidance entry requirements official government | tourism development | 14 | 14 | 0 | 0 |
| 10 | port authority maritime administration shipping connectivity UNCTAD | port development | 99 | 20 | 62 | 17 |
| 11 | rail services railways transport ministry public transport plan | railway | 225 | 40 | 66 | 119 |
| 12 | resilient infrastructure national development plan disaster resilience | resilient infrastructure | 239 | 51 | 127 | 61 |
| 13 | environmental monitoring air pollution water quality environment agency | air quality | 218 | 54 | 127 | 37 |
| 14 | ministry health surveillance epidemiological bulletin public health | public health | 42 | 11 | 0 | 31 |
| 15 | national disaster response plan civil protection emergency alerts | disaster risk management | 187 | 92 | 25 | 70 |
| 16 | telecom regulator ICT indicators internet connectivity ITU | digital connectivity | 216 | 118 | 66 | 32 |
| 17 | logistics performance supply chains import export trade profile WTO | trade logistics | 246 | 206 | 7 | 33 |
| 18 | food security drinking water sanitation agriculture FAO | water supply | 198 | 144 | 40 | 14 |
| 19 | national building regulations construction permits building code | building regulation | 231 | 53 | 0 | 178 |
| 20 | public events safety planning mass gatherings health guidance | mass gatherings | 236 | 16 | 0 | 220 |
| 21 | information integrity disinformation risk communication government | disinformation | 207 | 35 | 0 | 172 |
| 22 | media literacy journalism fact checking digital verification UNESCO | media literacy | 237 | 36 | 0 | 201 |
| 23 | legislation national laws government gazette legal database | regulatory reform | 209 | 115 | 71 | 23 |
| 24 | official census population survey statistics office | population census | 86 | 28 | 46 | 12 |
| 25 | climate risk profile weather meteorological service WMO | climate risk country profile | 215 | 131 | 50 | 34 |
| 26 | disaster risk financing insurance protection gap catastrophe risk | disaster risk financing | 230 | 67 | 99 | 64 |
| 27 | occupational safety and health labour inspection OSH ILO | occupational safety | 227 | 127 | 31 | 69 |
| 28 | business continuity planning disaster recovery small enterprises resilience guidance | business continuity | 209 | 21 | 129 | 59 |
| 29 | disaster lessons learned evaluation post disaster needs assessment IFRC | post disaster needs assessment | 230 | 65 | 0 | 165 |
| 30 | artificial intelligence national strategy digital transformation readiness UNESCO | artificial intelligence | 188 | 116 | 18 | 54 |

FR DZ MA TN SN BJ BF CM GN TG ML NE TD CI CD CG GA CF BI KM YT RE TF GP MQ MF GF BL PM PF NC WF MC HT DJ LU BE MG (D01–D30 in order) — prévention violence / élections / grèves / criminalité / registre commerce / jurisprudence / stabilité financière / protocole diplomatique / conseils voyageurs / ports maritimes / chemins de fer / infrastructures résilience / qualité air / santé publique / protection civile / télécommunications / logistique / eau potable / normes bâtiment / sécurité événements / désinformation / vérification des faits / journal officiel / recensement / météorologie / assurances / santé au travail / continuité activité / retour expérience catastrophe / intelligence artificielle

ES AR CO MX CL BO PE UY VE EC DO CR HN GT PA NI CU SV GQ PY PR (D01–D30 in order) — prevención violencia / elecciones / huelgas / estadísticas criminales / registro mercantil / jurisprudencia / estabilidad financiera / protocolo diplomático / avisos de viaje / puertos / ferrocarril / infraestructura resiliente / calidad aire / salud pública / protección civil / telecomunicaciones / logística / agua potable / código de edificación / eventos masivos / desinformación / verificación de hechos / diario oficial / censo población / meteorología / seguros / salud laboral / continuidad operativa / lecciones aprendidas desastres / inteligencia artificial

BR PT AO MZ ST CV GW TL (D01–D30 in order) — prevenção violência / eleições / greves / estatísticas criminais / registo comercial / jurisprudência / estabilidade financeira / protocolo diplomático / viagens / portos / ferrovias / infraestrutura resiliente / qualidade ar / saúde pública / proteção civil / telecomunicações / logística / água potável / construção / eventos / desinformação / verificação / diário oficial / censo população / meteorologia / seguros / saúde ocupacional / continuidade negócios / lições aprendidas desastres / inteligência artificial

SA AE BH KW QA JO OM YE IQ EG LY PS SY SD LB (D01–D30 in order) — منع العنف / انتخابات / الإضرابات / إحصاءات الجريمة / السجل التجاري / الأحكام القضائية / الاستقرار المالي / البروتوكول الدبلوماسي / إرشادات السفر / الموانئ / السكك الحديدية / البنية التحتية / جودة الهواء / الصحة العامة / الدفاع المدني / الاتصالات / سلاسل الإمداد / مياه الشرب / كود البناء / سلامة الفعاليات / التضليل / التحقق من الأخبار / الجريدة الرسمية / التعداد السكاني / الأرصاد الجوية / التأمين / الصحة المهنية / استمرارية الأعمال / الكوارث الدروس المستفادة / الذكاء الاصطناعي

Supplementary D09 routes with page readback. Guernsey is recorded by page. Additional Vatican search retained no new travel lead.

| Area | Search or route | ID |
| --- | --- | --- |
| TF | site:taaf.fr accès territoires subantarctiques activités autorisation terres australes | DX-260-9EFB27BD2A1 |
| BV | site:npolar.no Bouvetøya permit visiting island nature reserve | CT-074-6A20758A37 |
| FO | site:government.fo visa entry faroe islands | DX-234-3B4431AF304 |
| IM | site:gov.im Isle of Man immigration visit visa | DX-833-A0E602C0E85 |
| JE | site:gov.je entry Jersey visa visiting Jersey | DX-832-DC5FD8A89B2 |
| SJ | site:sysselmesteren.no entry visa Svalbard travelling | DX-744-E8D2CB47CB3 |
| CX | site:infrastructure.gov.au travel Christmas Island entry travel indian ocean territories | DX-162-F5FE2094490 |
| CC | site:infrastructure.gov.au travel Cocos Keeling islands entry requirements visitors | DX-166-6D00CC47D77 |
| HM | site:antarctica.gov.au entry permits Heard Island visits permits | DX-334-C47FA031F3C |
| NF | site:infrastructure.gov.au travel to Norfolk Island documents entry | DX-574-5ABF59CA77B |
| UM | site:fws.gov Pacific remote islands refuge visit special use permits access restrictions | DX-581-EFB3BB070DF |
| AX | site:visitaland.com travel to Åland passport travel information | DX-248-8BF7AE0D983 |
| GG | https://www.visitguernsey.com/planning/useful-information/travelling-to-guernsey/ | DX-831-6B055CEBF63 |
| VA | site:vaticanstate.va entry Vatican city access visitors Vatican regulations OR site:vatican.va visiting Vatican tourist | — |

Specific leads use register IDs with DX- omitted where present. S codes indicate shared context with observation year. A dash means no retained match. W02 marks cells outside this pass. Next prioritize national and subnational sources in local languages, especially gaps with no match. Seek contrary or superseding evidence before use.

| Series | ID | Context |
| --- | --- | --- |
| S1 | DX-INT-450B031A533 | World Bank · Proportion of women subjected to physical and/or sexual violence in the last 12 months (% of ever-partnered women ages 15-49) |
| S2 | DX-INT-DF44181D466 | World Bank · Political Stability - Governance estimate (approx. -2.5 to +2.5) |
| S3 | DX-INT-B61D4EB3D74 | World Bank · Intentional homicides (per 100,000 people) |
| S4 | DX-INT-04840BBC6F3 | World Bank · New businesses registered (number) |
| S5 | DX-INT-0E1EBBBB239 | World Bank · Rule of Law - Governance estimate (approx. -2.5 to +2.5) |
| S6 | DX-INT-951638E7AA2 | World Bank · Bank nonperforming loans to total gross loans (%) |
| S7 | DX-INT-DFD6830754F | World Bank · Liner shipping connectivity index (maximum value in 2004 = 100) |
| S8 | DX-INT-961DB5C306C | World Bank · Rail lines (total route-km) |
| S9 | DX-INT-0D9495558A2 | World Bank · Firms experiencing electrical outages (% of firms) |
| S10 | DX-INT-19DDAE5E004 | World Bank · PM2.5 air pollution, mean annual exposure (micrograms per cubic meter) |
| S11 | DX-INT-3655D2B1458 | World Bank · Disaster risk reduction progress score (1-5 scale; 5=best) |
| S12 | DX-INT-5FA5660EC81 | World Bank · Individuals using the Internet (% of population) |
| S13 | DX-INT-C3D4EE6C253 | World Bank · Logistics performance index: Overall (1=low to 5=high) |
| S14 | DX-INT-23EAD76D587 | World Bank · People using at least basic drinking water services (% of population) |
| S15 | DX-INT-8B439A220EC | World Bank · Regulatory Quality - Governance estimate (approx. -2.5 to +2.5) |
| S16 | DX-INT-B51A3AB016E | World Bank · Population, total |
| S17 | DX-INT-42B8C068F78 | World Bank · Droughts, floods, extreme temperatures (% of population, average 1990-2009) |
| S18 | DX-INT-904C6981027 | World Bank · Value lost due to electrical outages (% of sales for affected firms) |
| S19 | DX-INT-42C357CEA01 | World Bank · Researchers in R&D (per million people) |
| S20 | DX-INT-98D0576317A | ILOSTAT · Collective bargaining coverage |
| S21 | DX-INT-2F4838F26D8 | ILOSTAT · Strikes and lockouts |
| S22 | DX-INT-7DBBA2312B3 | ILOSTAT · Occupational injury rates, total · fatal |

| Area | Search name | D01 | D02 | D03 | D04 | D05 | D06 | D07 | D08 | D09 | D10 | D11 | D12 | D13 | D14 | D15 | D16 | D17 | D18 | D19 | D20 | D21 | D22 | D23 | D24 | D25 | D26 | D27 | D28 | D29 | D30 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DZ | Algeria | – | 012-9ED42EBE732 S2@2025 | W02 | S3@2023 | W02 | W02 | W02 | 012-3B26064690B | W02 | S7@2021 | 012-67864F46ED4 012-7F8EDECD74E S8@2021 | – | S10@2023 | W02 | W02 | 012-580BC7B8729 012-CC8C497CB9F S12@2024 | 012-2AB0E481B13 S13@2022 | W02 | – | – | – | – | S15@2025 | W02 | 012-BB12D357802 S17@2009 | 012-0B6F586E4C5 | 012-C9B4BD61950 S22@2004 | – | – | S19@2024 |
| EG | Egypt | 818-7C109C0EE3C S1@2014 | 818-F7C49DD6866 818-356A29ACA0A S2@2025 | W02 | S3@2017 | 818-75A0718BFB0 818-F1A5D30A5D6 S4@2022 | S5@2025 | – | 818-5D9DD4FE1F3 | W02 | W02 | W02 | 818-1D0E0B2458D S9@2025 | W02 | W02 | 818-AA2FEB2E9A2 | W02 | W02 | 818-83E0E560E89 818-0CE0F2EF4DC S14@2024 | 818-B183A386BA2 | – | W02 | CT-818-E84EAD76C2 | W02 | W02 | 818-7AFBC425471 S17@2009 | 818-5832C6A8344 S18@2025 | 818-9CFC4C6C89E 818-B907B9C1B7B 818-DE983D2090F S22@2014 | S9@2025 | – | 818-B5255FC4454 818-F41179C7B24 818-1714C70F929 S19@2024 |
| LY | Libya | 434-48AD2D7E39B 434-051B1B8C893 | 434-44FCD9C0C89 S2@2025 | – | – | W02 | S5@2025 | W02 | – | W02 | W02 | 434-AFC5B6AE0CB 434-DF1A7A9170E | – | S10@2023 | W02 | W02 | W02 | 434-39E09A27E3E 434-0D21BE23E8B S13@2022 | W02 | – | – | W02 | – | 434-35E66FE6C85 S15@2025 | W02 | 434-84B7638B8F6 S17@2009 | – | – | 434-3D263DF33FF | – | W02 |
| MA | Morocco | – | 504-23CCA792C2C S2@2025 | S20@2020 S21@2002 | W02 | S4@2024 | 504-3D8FC254387 S5@2025 | 504-FB296D41CD7 S6@2024 | – | W02 | S7@2021 | S8@2021 | S9@2023 | 504-23B3E237716 S10@2023 | W02 | 504-3E4FF765CE8 S11@2011 | S12@2024 | 504-0570F6E7DB7 504-4516BCCBEA5 S13@2018 | 504-096522EB80A S14@2024 | – | – | – | – | 504-3BC7D105EA5 S15@2025 | W02 | W02 | 504-8E3ED82473B S18@2023 | 504-69227204E6B 504-E988241A096 | S9@2023 | – | W02 |
| SD | Sudan | – | 729-0CD12F3CAE5 729-F35B591EC41 S2@2025 | 729-FEF29D190BA | S3@2008 | – | W02 | W02 | – | W02 | W02 | W02 | S9@2014 | S10@2023 | W02 | W02 | 729-8A34DD26132 S12@2017 | S13@2022 | W02 | – | – | – | – | 729-AD402DF3A00 729-0C31ECEDF27 729-E59F2AF2234 S15@2025 | W02 | 729-2A5626078B2 S17@2009 | W02 | – | S9@2014 | – | – |
| TN | Tunisia | 788-70E11057D5B | 788-14F0D7CF8AE S2@2025 | W02 | S3@2020 | 788-DF49F3E0902 788-9AF110D0E11 S4@2024 | S5@2025 | W02 | – | W02 | S7@2021 | S8@2021 | S9@2024 | 788-DE03E015DEC S10@2023 | W02 | W02 | S12@2024 | 788-7C1ED92A327 S13@2018 | 788-8D75BA5C936 788-DB22404038B S14@2024 | – | – | – | – | 788-609059FE567 S15@2025 | S16@2025 | 788-BA1E240107C 788-48C1237D74E 788-7AA78AF1075 S17@2009 | 788-8C1ED620E9F 788-33EBCD4B543 S18@2024 | 788-09C9A8741E3 788-CBB31490DDB 788-D2367C1D959 S22@2024 | S9@2024 | – | 788-86C721DC7F2 788-620BE6EE41F S19@2024 |
| EH | Western Sahara | – | – | – | – | – | – | – | – | W02 | W02 | – | – | – | – | – | – | 732-CB225C78267 | – | – | – | – | – | – | W02 | 732-B1D8A28480C 732-F3838DC38DB | – | – | – | – | – |
| IO | British Indian Ocean Territory | – | – | – | – | – | W02 | – | – | W02 | W02 | – | – | – | – | – | – | – | 086-43E40BB0B39 086-50AC5E88552 | – | – | – | – | 086-F6668763EA9 086-E2A3B67F155 086-E6B6714EEED 086-29A3935FBE6 | – | – | – | – | – | – | – |
| BI | Burundi | 108-862393E0E26 S1@2017 | 108-F36BF567943 108-1025B73AF62 S2@2025 | S21@2001 | S3@2016 | S4@2024 | W02 | 108-0B0AA9952BC S6@2025 | – | W02 | W02 | 108-6BA51036018 108-C2040CB2AA2 | 108-FA992FE573C 108-2630755E59D S9@2025 | S10@2023 | W02 | W02 | W02 | 108-7E2DCDB79AC 108-D16D5B1C22D S13@2018 | 108-822747AA69E 108-4AF2FE979C4 108-6CE7C10F706 S14@2024 | – | – | – | – | 108-CC47710EB82 S15@2025 | 108-6C6CEA1FFDC 108-87C915CBC14 108-B5F57BBBA1F S16@2025 | 108-89F38E92AD2 108-4310F8DE711 S17@2009 | S18@2025 | S22@2021 | S9@2025 | 108-F593C4D5716 | 108-A174469DAFE S19@2018 |
| KM | Comoros | S1@2012 | W02 | – | – | W02 | 174-8F2E76106C9 S5@2025 | 174-337230A11C0 S6@2022 | 174-B7C8E98FE2A 174-79884DA1471 174-96C85AF798C | W02 | W02 | – | 174-6D13DE595BF S9@2025 | S10@2023 | W02 | S11@2011 | 174-27B62859223 174-60EA245E746 S12@2024 | 174-24DFA6679BC 174-5600A4EA83C S13@2018 | W02 | – | – | – | – | 174-113D6E712DC S15@2025 | W02 | 174-50FCB287C28 174-2918140438F S17@2009 | S18@2025 | S22@1986 | S9@2025 | – | – |
| DJ | Djibouti | – | 262-D9996B997E0 S2@2025 | – | – | S4@2024 | 262-413D6D52D0F S5@2025 | S6@2024 | – | W02 | 262-F7A12B6198A S7@2021 | 262-19D79117B36 S8@2003 | 262-7A693E489AF S9@2025 | S10@2023 | W02 | W02 | 262-B005D265991 S12@2024 | 262-B06C31D9A9D 262-7D7F04C50B8 262-968DCC7F59E S13@2022 | S14@2024 | – | – | – | – | 262-F1D9C8302B5 S15@2025 | S16@2025 | 262-F9A06826A59 262-D9A2502C6E5 262-D3ABA22E2C5 262-B4E013714D0 S17@2009 | S18@2025 | 262-985A420A801 | S9@2025 | 262-560B099D560 | W02 |
| ER | Eritrea | – | S2@2025 | 232-7680DE4B4C2 | S3@2012 | – | S5@2025 | – | – | W02 | W02 | – | S9@2009 | S10@2023 | W02 | – | 232-6A89F16CE4A S12@2020 | 232-9774D6DB13A S13@2018 | W02 | – | – | – | – | S15@2025 | W02 | S17@2009 | S18@2009 | – | S9@2009 | 232-D5194F8E4A8 | 232-3BDBF5D85E2 |
| ET | Ethiopia | S1@2016 | S2@2025 | S20@2019 | S3@2012 | S4@2024 | 231-E899D06244C 231-8249AC49324 S5@2025 | W02 | – | W02 | W02 | 231-E171602FCC0 S8@2018 | S9@2025 | S10@2023 | W02 | W02 | 231-DD7D124CA50 231-ACC50E3FCA1 231-647A78E1621 S12@2024 | 231-0316ECF4FB1 231-FD1F83913E5 231-18B478580E1 S13@2016 | 231-B76359A9BB8 231-2CFF9E5FF3E 231-72BBFE0AE30 231-4B29A18E03E 231-F303192B7EE S14@2024 | – | – | – | 231-842C40CA0CC | S15@2025 | W02 | 231-3984F96E2A9 231-1DA9C066A32 S17@2009 | 231-AF6631ABA65 S18@2025 | W02 | S9@2025 | W02 | 231-3DC19246713 231-101DF8BC0BE S19@2017 |
| TF | French Southern Territories | – | – | – | – | – | – | – | – | 260-9EFB27BD2A1 | W02 | – | – | – | – | – | – | 260-D530920627A | – | – | – | – | – | – | W02 | 260-678F027FCC1 260-1757326DDD2 | – | – | – | – | – |
| KE | Kenya | 404-5E39B7676EC S1@2014 | 404-8601809025F 404-AC72092898E 404-0EA9F949039 S2@2025 | S20@2019 S21@1997 | S3@2022 | 404-3A4B0C2363B S4@2024 | W02 | 404-395649319A6 404-0484C1ED128 404-306DE4FCCB0 404-F78D5FB3D9D S6@2024 | 404-E7456B1FA13 | W02 | W02 | 404-60EABB6C9E8 S8@2004 | S9@2025 | S10@2023 | W02 | W02 | 404-B095C2BD9C4 404-57921670F0F 404-3CDB9781CF3 S12@2024 | 404-EF2BBC788BF 404-704370D05EC 404-A303E0AEC85 404-124EAC1FB6D S13@2018 | 404-F42A7F1531E 404-73F03A1B809 404-0AB65AB3BAC 404-FD262531ED6 404-79127019E60 404-FAA0419C6AE 404-D259A977232 S14@2024 | 404-C9E52AD224D | – | W02 | 404-CD4A52548BD 404-A27C8325324 | S15@2025 | W02 | 404-3C7F8A9705F 404-A656B11C5C1 404-B7A7C42F447 S17@2009 | 404-1C68C3EBF11 S18@2025 | 404-F310CF250C5 404-A6E2A841CD5 S22@1978 | W02 | 404-1FDCF1275DE | W02 |
| MG | Madagascar | – | 450-A4A296FEA9E 450-AE676DE3C25 S2@2025 | W02 | – | S4@2024 | S5@2025 | 450-06A5375BB63 S6@2024 | – | W02 | W02 | S8@2021 | W02 | S10@2023 | W02 | 450-1469917FF89 S11@2011 | 450-2F70F15E213 450-5BD95E5180A S12@2024 | 450-0957C183120 450-6B44CA8C8A7 S13@2022 | 450-6854291333A 450-1C1B89C9C3B 450-8D2F1AD2C1F S14@2024 | – | – | – | 450-3F33740B22B | S15@2025 | W02 | S17@2009 | S18@2022 | W02 | S9@2022 | 450-31BB664FC00 | 450-F08FAF68F8F S19@2018 |
| MW | Malawi | S1@2016 | W02 | S20@2013 | S3@2012 | W02 | W02 | S6@2023 | 454-587916A4736 | W02 | W02 | W02 | 454-4EBC795125C S9@2025 | 454-115725377B5 S10@2023 | W02 | 454-A5A0A86BF9C 454-D165B9C6B3C 454-A4C1559D4CD S11@2011 | 454-89893D96306 454-96D843FE8ED S12@2024 | 454-9D1DC1C93BD 454-473E7081B45 454-E3712A47CC4 454-3D00BD4D1C1 S13@2018 | 454-5ACD9E78DF4 454-0769138D570 454-C6BE3970AB5 S14@2024 | 454-71B133D35EC | – | – | – | S15@2025 | W02 | W02 | W02 | S22@1978 | 454-A4C1559D4CD S9@2025 | 454-582B1A352BA 454-14BBAD4E981 454-1CF8FB7FC24 | 454-E4A55F30714 454-79D6F561175 S19@2019 |
| MU | Mauritius | – | S2@2025 | W02 | S3@2022 | S4@2024 | 480-9A5B213D197 S5@2025 | S6@2025 | – | W02 | W02 | – | S9@2023 | S10@2023 | W02 | S11@2011 | S12@2024 | 480-710190AEDFA S13@2022 | 480-30BB22370BD 480-9044C297669 480-C7EA76E6B35 S14@2024 | – | – | W02 | – | S15@2025 | W02 | 480-543D07CD777 S17@2009 | S18@2023 | W02 | S9@2023 | – | 480-3DC647FD3A5 480-7E2A8CCD78B S19@2024 |
| YT | Mayotte | – | – | – | – | – | – | – | – | W02 | W02 | – | – | – | – | – | – | – | 175-EAFF8775EC2 | – | – | – | – | – | – | – | – | – | – | – | – |
| MZ | Mozambique | 508-C61CB4CCBC7 S1@2015 | 508-DA8A7DEE92A S2@2025 | – | S3@2011 | S4@2020 | W02 | S6@2025 | – | W02 | S7@2021 | S8@2011 | S9@2025 | S10@2023 | W02 | W02 | 508-49F38C2AAB3 S12@2024 | 508-577E912217F 508-B2961401348 S13@2016 | 508-21624A446D0 508-B9CC047EB8B 508-A752AB95FBF 508-1E60B6E0894 508-5194471C26A S14@2024 | – | – | – | – | S15@2025 | W02 | 508-D9B44B216D6 S17@2009 | S18@2025 | 508-98FDB5CABC6 508-A74472AFEE8 508-8C96E6B8E0F | S9@2025 | W02 | 508-AF30D781DED 508-962172340E9 S19@2015 |
| RE | Réunion | – | – | – | – | – | – | – | – | W02 | W02 | – | – | – | – | – | – | – | 638-3C453D66D7A | – | – | – | – | – | W02 | – | – | 638-23591366F0F S22@2014 | – | – | – |
| RW | Rwanda | 646-BEE21DFF2EA S1@2015 | S2@2025 | S20@2019 S21@1999 | 646-0D6F938BA0D S3@2020 | S4@2024 | W02 | S6@2024 | 646-8372F7BEAEE | W02 | W02 | – | S9@2023 | W02 | W02 | 646-3BE9DFB035A | 646-A9A53BDD8FD S12@2024 | 646-9394297F310 646-DA001BA2621 646-B403E610038 S13@2022 | W02 | – | – | W02 | – | W02 | W02 | 646-A784DAC8D02 646-7076736F5D3 646-502F49C14E2 S17@2009 | 646-88F576E195A S18@2023 | – | W02 | 646-3481B12C465 | 646-8039A30366B 646-1F10816682A 646-F5B780F0A20 646-854B489539A S19@2023 |
| SC | Seychelles | – | 690-4492E25F978 S2@2025 | S21@2023 | 690-31F710C3638 S3@2022 | W02 | W02 | W02 | 690-F923237F76A 690-15167C189A0 | W02 | W02 | – | 690-EF9F0DA5671 S9@2023 | S10@2023 | W02 | 690-B8760F8AD9B | 690-5E2E234D238 690-55D25FD578A S12@2024 | 690-1CB4D1C3E8F 690-35C290CBEA9 | 690-EF9F0DA5671 690-496E3E2AB85 690-E194C44CA51 S14@2024 | – | – | – | – | 690-2B19D53609C S15@2025 | 690-2A01A187322 690-BCED68BE02C 690-304915EAC8F 690-12585761415 S16@2025 | 690-BA03102B8FD S17@2009 | 690-EF9F0DA5671 S18@2023 | – | S9@2023 | 690-CF78C14EDB9 | S19@2005 |
| SO | Somalia | – | 706-2F7E2970D43 S2@2025 | – | – | W02 | 706-4708D0BB6CB S5@2025 | S6@2025 | 706-D4F80E12F2C | W02 | W02 | – | S9@2025 | 706-896C4291B05 S10@2023 | W02 | W02 | 706-4FEBCA37868 S12@2024 | 706-1670F62C8AC S13@2022 | 706-117C15C1B3F 706-2705DF0277D S14@2024 | 706-F8B49E39470 706-C42A4A1292F | – | – | – | 706-BCDC85036EB S15@2025 | W02 | S17@2009 | W02 | 706-81F27C29FE9 | S9@2025 | 706-31CB0699584 706-D41E508C7D9 706-EC43ECE426B 706-832DCD412BA | – |
| SS | South Sudan | W02 | W02 | 728-3CD1B1D3CB0 | W02 | S4@2016 | S5@2025 | 728-945F9570552 | 728-56E29C8CA5F 728-422886DE0CC 728-6A89BF6F5AC | W02 | – | – | S9@2024 | S10@2023 | W02 | 728-39539908B89 | 728-CB6F37C889F S12@2019 | – | W02 | W02 | – | W02 | W02 | 728-F4348428713 728-A2E18A3C387 728-1C3DB45F74E S15@2025 | W02 | 728-D29ABC97FF6 | 728-C3A4C365D8C S18@2024 | 728-E28CF5575AD 728-41EEBAF4024 | S9@2024 | 728-39352C07D03 | – |
| UG | Uganda | S1@2016 | 800-F642144B5F8 800-C33DF89CF7A 800-257E3A2BD84 S2@2025 | S20@2019 S21@2004 | W02 | W02 | W02 | S6@2024 | 800-A409CDD0CBC 800-E26299116FB | W02 | W02 | 800-109F274C3A9 S8@2002 | S9@2025 | 800-3C6F416988C S10@2023 | W02 | – | 800-F1D69FBDEDA S12@2024 | 800-C4E94678079 800-51BFBA21566 800-D8626610AFF S13@2018 | 800-E2831FC0EA4 800-7CB3FEB8A72 800-8A67D656699 800-94FE30BD1DA 800-6362C076398 800-6F026BF7B1A S14@2024 | 800-94379514921 | W02 | 800-A51F9FA4A0D | – | 800-B2213C2B41B 800-0E69F26B84E S15@2025 | S16@2025 | 800-549319FC634 800-C6FB9B28723 S17@2009 | S18@2025 | 800-82865122676 800-2181E99114E 800-99730F9E284 800-08F9BB8D1D2 | W02 | – | 800-A51F9FA4A0D 800-368AF339F91 800-9FC1DCC525E 800-92FACF32319 800-32D33852C21 800-9DDE7EE762C 800-1CCFAE27731 800-AABB80B23CA 800-677B2282432 S19@2023 |
| TZ | Tanzania | 834-8989158E965 834-F4CFD63DDA4 S1@2016 | 834-A96717F500C S2@2025 | 834-DD96F0BEA02 | W02 | W02 | W02 | 834-76C85808774 834-1E2649FE4A7 834-886D3A9A35F 834-484C4B84A4B 834-2EC1F568EB7 834-93E02E80974 S6@2025 | 834-6C65AB39325 | W02 | W02 | 834-4284A70DDFC S8@2017 | 834-D68F4C5FAE3 S9@2023 | 834-5DD0DEBA69B S10@2023 | W02 | S11@2011 | W02 | 834-E123855BB50 834-CD012B6C769 S13@2016 | 834-1364D6E543E 834-B15E21528B8 834-4600248F430 834-FA17C9F4D2D S14@2024 | W02 | – | – | 834-2C42A4F7D1D | 834-CCD21C8DD38 S15@2025 | W02 | S17@2009 | 834-D37123C8B94 834-A892EDD4577 S18@2023 | 834-2CD1BA82985 834-3BAE14CC66E 834-67906D984A3 | W02 | – | 834-34042DB7A03 834-2D10EC9F321 S19@2013 |
| ZM | Zambia | 894-C7C68F23879 S1@2014 | W02 | W02 | S3@2015 | S4@2024 | S5@2025 | S6@2025 | – | W02 | W02 | 894-B7420F514CD 894-48C4DDB059D S8@2019 | S9@2025 | S10@2023 | W02 | 894-7D85395C9E8 894-BF951428847 894-8B60428E70F S11@2011 | 894-74919E1391F S12@2024 | 894-F961D84D9DE 894-79B7D248180 S13@2018 | 894-34A9B75968F 894-5DAE51CB420 894-FE44F883CEE 894-90B12573E80 S14@2024 | – | – | 894-31759BE90C9 | – | 894-5A35BEA72A4 S15@2025 | W02 | S17@2009 | W02 | – | W02 | – | W02 |
| ZW | Zimbabwe | 716-9FC814E072B S1@2015 | S2@2025 | W02 | S3@2022 | S4@2024 | S5@2025 | – | 716-C369A953135 716-2C63A493729 | W02 | W02 | S8@2020 | S9@2025 | S10@2023 | W02 | W02 | S12@2024 | 716-AB0A913EC5E 716-90E19BD096F 716-83F40CCB313 716-C506BD611C9 S13@2022 | 716-921638DE515 716-C1698DBBC70 716-42092B9CCDF 716-71D2FA242CB 716-B5E51625E7A 716-A49D6A6720A 716-DDAB2FF1EFD S14@2024 | – | – | – | – | S15@2025 | W02 | – | 716-0768900216B 716-11F1D0A7DC6 S18@2025 | S22@2022 | S9@2025 | 716-E6E66FB1654 716-1EFBA798514 | W02 |
| AO | Angola | S1@2016 | S2@2025 | – | 024-A9D748E0931 S3@2016 | W02 | S5@2025 | 024-481D724E505 024-90E7FE4931F S6@2024 | – | W02 | S7@2021 | – | S9@2024 | S10@2023 | W02 | 024-94575318112 | S12@2024 | 024-53FD08D7108 024-96F96D45D2B S13@2022 | 024-732F1DE040B 024-1703269A6C6 024-CA3B8217953 024-639C7AD2ED2 S14@2024 | – | – | – | – | S15@2025 | W02 | 024-F9FE7ADAFD4 S17@2009 | 024-16DBB44BDDA S18@2024 | 024-0F8ACF754FA | S9@2024 | 024-F55D0382CDD | W02 |
| CM | Cameroon | 120-424517BBCD4 S1@2014 | S2@2025 | S20@2016 S21@1986 | W02 | 120-2958868D896 | S5@2025 | S6@2023 | – | W02 | S7@2021 | S8@2021 | S9@2024 | S10@2023 | W02 | 120-BD915C59259 | 120-B314099784D S12@2024 | 120-D764F1C97DB 120-5DA3D3F5D73 S13@2022 | W02 | – | – | W02 | – | S15@2025 | W02 | W02 | S18@2024 | – | S9@2024 | – | 120-0E5BE838718 |
| CF | Central African Republic | 140-2C6EA30F2CC S1@2006 | 140-C43B4781F8D S2@2025 | S21@2008 | S3@2016 | S4@2024 | S5@2025 | 140-9F9139A146A 140-A87FE863D57 S6@2023 | – | W02 | W02 | – | S9@2023 | S10@2023 | W02 | – | 140-7724172AB64 S12@2024 | 140-B7CBF9AFB08 S13@2022 | W02 | – | – | – | – | S15@2025 | W02 | S17@2009 | S18@2023 | – | S9@2023 | – | 140-AC2D1879520 140-BACDFD108F1 |
| TD | Chad | 148-C1E9053614E 148-FD4C306BEEA S1@2015 | W02 | – | – | S4@2024 | 148-F2856511210 S5@2025 | W02 | – | W02 | W02 | – | 148-4B4E48FFD6F S9@2023 | S10@2023 | W02 | W02 | 148-9619395FD59 148-4C611D06C51 S12@2024 | 148-E208AF5C3E9 148-DCC446CBF10 S13@2018 | 148-23432F4ADA4 148-D90BDE44A98 148-726FDDEE822 148-540C2CA75BA S14@2024 | – | – | – | – | S15@2025 | W02 | 148-1337AFCA3DC 148-8877092F151 S17@2009 | 148-06E6207DF7F S18@2023 | S22@1987 | S9@2023 | – | 148-6D4662915EB 148-F0FD7B00CA4 148-A6307964B3C 148-611219C14BA 148-16C9D19A0AE S19@2016 |
| CG | Congo | – | 178-D9415E13E33 178-00ECF398829 178-F5F66684BDC S2@2025 | – | – | S4@2024 | S5@2025 | W02 | – | W02 | W02 | W02 | S9@2024 | S10@2023 | W02 | – | S12@2024 | 178-3E5558CB270 178-6591755476D S13@2022 | 178-285A62ED3D8 178-BB75451EDE4 178-0F5A8B158BD S14@2021 | – | – | – | – | S15@2025 | S16@2025 | S17@2009 | S18@2024 | W02 | S9@2024 | – | W02 |
| CD | Democratic Republic of the Congo | W02 | 180-D98E46E5A7D S2@2025 | – | – | S4@2024 | 180-D5500257F96 S5@2025 | 180-F2493FFEDB0 180-39219353DE2 180-6B5091008A4 S6@2025 | – | W02 | S7@2021 | S8@2021 | S9@2024 | S10@2023 | W02 | 180-A49134F78B9 | W02 | 180-AEC687A13E0 S13@2022 | 180-6CF239846B4 180-B5F94C6FCFF 180-93214D2F514 180-2774C24C554 S14@2024 | – | – | – | – | S15@2025 | W02 | S17@2009 | S18@2024 | – | S9@2024 | W02 | S19@2015 |
| GQ | Equatorial Guinea | S1@2011 | 226-DCE8B3A2101 226-A13AEC4C29C S2@2025 | W02 | – | – | 226-5DFCAD8B9AF S5@2025 | 226-A4A624DD5A4 S6@2023 | W02 | W02 | W02 | – | S9@2024 | S10@2023 | W02 | – | 226-B440EB0E53E S12@2024 | S13@2018 | 226-59F44E079A2 226-DFA85B5D88B S14@2017 | – | – | – | – | S15@2025 | W02 | – | S18@2024 | – | S9@2024 | – | 226-C0EFF73C6E4 226-F2AEF0A808E |
| GA | Gabon | 266-CCEDFF3A588 S1@2012 | 266-64EDEA94B15 266-5B478B5F9E5 S2@2025 | W02 | – | S4@2024 | S5@2025 | S6@2023 | – | W02 | W02 | S8@2021 | S9@2025 | S10@2023 | W02 | – | S12@2024 | 266-DA9AF251792 266-7D9B2B01584 266-DDCFA0D3E8B S13@2022 | 266-FCADD963216 266-8E3DB275AB1 S14@2024 | – | – | – | – | S15@2025 | W02 | 266-50DC022A8E1 266-DF4BA2B7E11 | S18@2025 | S22@1999 | S9@2025 | – | W02 |
| ST | Sao Tome and Principe | S1@2009 | 678-C61B287476A S2@2025 | – | S3@2011 | 678-5AEEF882F9C S4@2020 | 678-5C9E44D028B S5@2025 | S6@2025 | – | W02 | W02 | – | S9@2025 | S10@2023 | W02 | – | S12@2024 | 678-490CAF51016 678-9384B9F6D92 S13@2018 | W02 | – | – | – | – | 678-8B20C4A0667 678-AA1D378833D S15@2025 | W02 | 678-FACA03A3C16 | S18@2025 | – | S9@2025 | – | W02 |
| BW | Botswana | W02 | W02 | W02 | 072-F651CF0A56F S3@2021 | S4@2024 | S5@2025 | S6@2025 | 072-739C14F8275 | W02 | W02 | S8@2021 | S9@2023 | S10@2023 | W02 | 072-9B1C6A31209 072-45EA109D77E S11@2011 | S12@2024 | 072-1C46FD8A088 S13@2022 | 072-440571F9FA2 072-F5786198064 S14@2024 | – | – | – | 072-07C56657249 | 072-3940E90B39C S15@2025 | W02 | S17@2009 | S18@2023 | W02 | 072-655D9105754 S9@2023 | – | 072-AA703928114 072-9679FDBAD47 S19@2013 |
| SZ | Eswatini | – | 748-184BD7B7C89 748-1405FF3C8DF S2@2025 | S20@2016 S21@2019 | S3@2021 | S4@2024 | W02 | W02 | W02 | W02 | W02 | S8@2011 | S9@2024 | S10@2023 | W02 | – | 748-6CB57713B36 S12@2024 | 748-FB1E618FE5F | 748-C44D02FBB8B 748-8DE93013FE9 748-837ECFA4B9F S14@2024 | – | – | 748-2B8CBF7C3FC | – | CT-748-E8A001B15D 748-2C560CFE3F3 S15@2025 | S16@2025 | 748-1F84B94358E 748-ECF7E22C609 S17@2009 | W02 | W02 | S9@2024 | – | 748-884558C5C46 748-137F289AC3C 748-1488FE7D682 748-8487AA864C6 S19@2015 |
| LS | Lesotho | 426-B9CCC8FD780 | S2@2025 | – | 426-4569828E5CA 426-2859D90BD14 S3@2008 | W02 | S5@2025 | W02 | – | W02 | W02 | – | S9@2023 | S10@2023 | W02 | W02 | S12@2024 | 426-028A252474A 426-10F60CBF305 426-059C5FB225C S13@2018 | W02 | 426-0B112149119 | – | – | 426-93DC728CA74 | 426-A68CE70FBFA S15@2025 | W02 | W02 | W02 | W02 | S9@2023 | – | 426-67B9D10CA54 426-C8B7D58C497 426-D98052C5EFD 426-A5803B982F8 426-9BA77DC508B S19@2023 |
| NA | Namibia | S1@2013 | S2@2025 | W02 | S3@2021 | S4@2024 | S5@2025 | S6@2025 | – | W02 | S7@2021 | – | S9@2024 | S10@2023 | W02 | – | S12@2024 | 516-3E6F7C67C50 516-F4AB519E1FC S13@2022 | 516-B507E8F2D9A 516-3E6F7C67C50 516-5E6C692A1D4 516-AB152E5AF45 S14@2024 | – | – | – | – | 516-0EAACFCE6FC S15@2025 | W02 | 516-1B8C661FE3F 516-F9FE2EEA6AC S17@2009 | 516-F7E4E387599 S18@2024 | 516-E4959C4C891 S22@2001 | S9@2024 | 516-CD29C8E90A3 | 516-CE33FCE522C S19@2022 |
| ZA | South Africa | W02 | 710-4783298CD73 S2@2025 | S20@2019 S21@2024 | W02 | S4@2024 | S5@2025 | 710-5F26AD7069B S6@2024 | 710-8A072705158 | W02 | S7@2021 | S8@2021 | 710-E8142E4F0E2 S9@2020 | S10@2023 | W02 | W02 | S12@2024 | 710-91CF4E8CF0F 710-C73EDD10B90 710-91470503151 710-F756760B9E5 S13@2022 | 710-D157D2E641A 710-19117225E0B 710-554653CE79F S14@2024 | 710-DE77A8351D4 | – | W02 | 710-944613CCF6B | 710-00F498AD719 710-2E451B50323 S15@2025 | W02 | S17@2009 | W02 | 710-F5B5C91296E 710-D3F9B70E690 710-13E9636BEC6 S22@2024 | 710-CCAF0EED7C2 S9@2020 | – | 710-C9CA34854E6 710-7AE6B1FD422 S19@2022 |
| BJ | Benin | – | 204-B88B19C3CD5 S2@2025 | 204-496BDAF0AA4 S21@2018 | S3@2017 | S4@2024 | 204-D3A2226F1C6 S5@2025 | – | – | W02 | 204-C9284557DB8 S7@2021 | S8@2006 | 204-47E727A1675 S9@2024 | 204-4E3CF9CF373 S10@2023 | W02 | – | S12@2024 | 204-5CFC6F80399 204-15FD567AAB4 S13@2022 | 204-BF2A7CB4BA2 204-8E60AEEBA24 S14@2024 | – | – | – | – | W02 | W02 | 204-224DB173163 204-EBF4791EBCB S17@2009 | S18@2024 | W02 | S9@2024 | – | W02 |
| BF | Burkina Faso | S1@2010 | 854-8978334DBFD 854-A3D0F8729AF 854-E6A7FE1D85F S2@2025 | S21@2022 | S3@2017 | S4@2024 | 854-50B50712E4A S5@2025 | – | – | W02 | – | S8@2021 | 854-7297F62D775 S9@2024 | S10@2023 | W02 | 854-EB5D99FA92B 854-63DD508CA6F | S12@2024 | 854-5B7BE63CFA7 S13@2022 | W02 | – | – | 854-92CA7416A69 | – | W02 | W02 | 854-541A68F363C 854-C6AE7B76B63 S17@2009 | S18@2024 | S22@2000 | S9@2024 | – | S19@2010 |
| CV | Cabo Verde | S1@2005 | W02 | S21@1997 | S3@2020 | S4@2024 | S5@2025 | 132-7168BC7A051 | – | W02 | W02 | – | 132-219B9B74FB5 S9@2024 | W02 | W02 | 132-8917F0DC620 132-B58E905D5B6 132-0018FF0D13A S11@2011 | 132-EB703645A8A S12@2024 | 132-5FA92F0B9AB | W02 | – | – | – | – | S15@2025 | S16@2025 | 132-0018FF0D13A S17@2009 | S18@2024 | 132-E84274F0234 S22@1982 | S9@2024 | 132-40C5A7CDE41 | 132-5CC877F9946 132-E84274F0234 132-93CF35FBA8B S19@2014 |
| CI | Côte d'Ivoire | S1@2012 | 384-CF865C4B01B 384-2835ED85B48 S2@2025 | – | – | S4@2024 | S5@2025 | – | – | W02 | 384-4D53665B8F8 S7@2021 | 384-1689305E4CC S8@2021 | S9@2023 | S10@2023 | W02 | S11@2011 | S12@2024 | 384-CD570902451 S13@2018 | 384-2555BD1478C 384-E5D155C8EB8 S14@2024 | – | – | – | – | 384-0DB9A4DC7E0 S15@2025 | W02 | 384-159388C8B02 384-49C73136B18 S17@2009 | S18@2023 | – | S9@2023 | – | W02 |
| GM | Gambia | 270-DE1A03D9BAF S1@2013 | S2@2025 | – | – | 270-218B8C8534D S4@2024 | W02 | S6@2022 | 270-94416CFE0FA | W02 | W02 | – | S9@2023 | S10@2023 | W02 | W02 | S12@2024 | 270-BB4E0A8EE47 270-107275CF6E9 270-33F5053F5BF S13@2022 | 270-29A3B5660D4 270-0901C8FC6BE S14@2024 | – | – | W02 | 270-8B1FE2BA10F | S15@2025 | W02 | S17@2009 | 270-6CED2921714 S18@2023 | – | S9@2023 | – | 270-08A2D059BAD 270-CDEA7055B0F 270-2BA502F06B8 270-997B1470BD6 S19@2018 |
| GH | Ghana | 288-B531D636E96 S1@2008 | W02 | W02 | S3@2022 | S4@2024 | W02 | W02 | – | W02 | 288-2BE871F9D44 S7@2021 | W02 | S9@2023 | W02 | W02 | W02 | 288-EE96F076395 S12@2024 | 288-FFE8D25B497 288-B0130B03D3F 288-29FD1743EED S13@2022 | W02 | 288-E3E92FF9992 | – | 288-98C5BDB1056 | 288-DDE5860B6FD | 288-42A12C7F8FF S15@2025 | W02 | S17@2009 | S18@2023 | W02 | S9@2023 | – | W02 |
| GN | Guinea | – | W02 | W02 | – | S4@2024 | S5@2025 | W02 | – | W02 | W02 | – | S9@2025 | S10@2023 | W02 | – | S12@2024 | 324-776F1B3DE76 324-AEE4E962350 S13@2022 | 324-85817D3EE1F 324-C35E14C5D61 324-B5A10419DD5 S14@2024 | 324-1E8F11A6945 | – | – | – | W02 | W02 | W02 | S18@2025 | 324-3BC60DAFA68 S22@1996 | S9@2025 | – | W02 |
| GW | Guinea-Bissau | W02 | 624-1A3992F51B4 624-1BBF78B196B S2@2025 | – | S3@2017 | S4@2024 | 624-C20D74F947B S5@2025 | 624-4498456C3E1 624-B47E22F66BF | – | W02 | S7@2021 | – | S9@2025 | S10@2023 | W02 | S11@2011 | S12@2024 | S13@2022 | 624-D4C60BCEFDD 624-26906499284 624-6A9155CB04E S14@2024 | – | – | 624-0F0EE6D8849 624-1A99F3D421C | – | 624-84A79FCD5DA S15@2025 | W02 | 624-D47B8F2ACCB S17@2009 | S18@2025 | S22@1990 | S9@2025 | – | – |
| LR | Liberia | S1@2007 | 430-60952686116 430-25661394AAB S2@2025 | 430-3099AA3031E | 430-A5068F61AD2 S3@2012 | 430-7EB0DEC75B3 S4@2024 | S5@2025 | 430-BC55B2783F7 | – | W02 | W02 | 430-BBBCF1933AE | S9@2025 | 430-978535CDA0D 430-02C84A27CE9 S10@2023 | W02 | 430-2A16D640922 430-60FC44E893D | 430-EDC1C647775 430-2C9A21B0D30 S12@2024 | 430-8FED3FCCFAF 430-1304C5DC676 430-62913BE746B S13@2022 | W02 | 430-CD50F44B4E6 | – | – | – | 430-678B87B7059 430-45D0D178B19 430-0DCCA4D4E8E S15@2025 | W02 | 430-4527A07BC27 430-AA8AE3CF808 430-0B7519A587F 430-99E98122997 S17@2009 | S18@2025 | 430-0B60C8259AC 430-4AB230423DB | W02 | – | 430-18C2F0018E7 |
| ML | Mali | 466-874C4E29F17 S1@2006 | 466-A13BB02AE06 S2@2025 | – | W02 | S4@2020 | S5@2025 | – | – | W02 | – | S8@2002 | 466-34A46D3BDF8 S9@2024 | S10@2023 | W02 | W02 | 466-C22D576E674 466-5A775090A00 S12@2024 | 466-BEB32CA79F9 466-FA72A8B5EE6 S13@2022 | 466-62B97157DA5 466-B90B47DFEA5 466-AF5FFC70FD1 S14@2024 | – | – | – | – | S15@2025 | W02 | S17@2009 | S18@2024 | W02 | S9@2024 | 466-A8237B272E0 | S19@2023 |
| MR | Mauritania | – | 478-0C025B477C0 S2@2025 | – | S3@2020 | S4@2024 | 478-EE414B52134 S5@2025 | 478-2CC2090B218 | – | W02 | S7@2021 | S8@2021 | S9@2025 | S10@2023 | W02 | – | 478-F2FC7936487 S12@2024 | 478-A9FD415C44B 478-B1D4F12B677 478-26A2A7F745E S13@2022 | 478-F7621F247D4 478-5A82E808BE2 478-3869142E5D4 478-9CB8DA9D5DE 478-E8049948A88 S14@2024 | – | – | – | – | W02 | W02 | 478-3AB44AC8C16 478-38F1DEBA839 478-791EE62DF35 S17@2009 | 478-9432F918942 478-8DE37EA083A S18@2025 | – | S9@2025 | – | W02 |
| NE | Niger | – | 562-B3C353103B0 562-D98A492A430 562-BFF6D22C4F6 S2@2025 | S20@2008 S21@1991 | W02 | S4@2024 | S5@2025 | – | – | W02 | W02 | – | S9@2025 | S10@2023 | W02 | – | 562-3B1F302113D S12@2024 | 562-2013B4E4F95 562-C852ACBBD8C S13@2018 | 562-914C91436C4 562-06026424F54 562-A6965C65E84 S14@2024 | – | – | – | – | 562-718CBE9C933 S15@2025 | W02 | 562-54EF91DD238 S17@2009 | 562-D01AB4099E4 562-B99B8A95D39 S18@2025 | S22@1994 | S9@2025 | – | S19@2013 |
| NG | Nigeria | 566-2CA45585CA5 S1@2013 | W02 | W02 | W02 | 566-AF7E233A627 S4@2022 | W02 | W02 | – | W02 | S7@2021 | W02 | S9@2025 | 566-0550E82DB0D S10@2023 | W02 | 566-E5EAE23A488 566-B97D40DCA82 566-E6C64ABA685 S11@2011 | 566-3009BB938DB S12@2024 | 566-24F7F7567DA 566-45167280DC3 S13@2022 | 566-997649D56D4 566-539DA11EB45 566-EFEA4427A24 566-5986A5DF8DA 566-3A301D9B982 566-3B427114384 S14@2024 | 566-FA1F819CB94 | W02 | – | 566-A1A56B3378F | S15@2025 | W02 | S17@2009 | 566-A7466C7A15A S18@2025 | 566-7AEC7679153 566-E1E45C6AAD2 566-321DE35B8FF 566-0E76C5C136E 566-A10A6C11314 566-F1CAB6A4057 566-7E7A9C632FE | W02 | 566-35BB017A856 | W02 |
| SH | Saint Helena | – | – | S21@2005 | 654-9A129AE52D5 | – | 654-6B0F1A7AD5C 654-E5C2A4D7317 | 654-C045EDCAFE3 | – | W02 | W02 | – | 654-DF0BADDC427 | – | 654-7FEC096D5AA | 654-3CE6AD79426 | – | 654-C13A37B5490 CT-654-035D474CEB | W02 | – | – | – | – | 654-E5C2A4D7317 654-E9ED2E2F603 654-2799648218C | 654-5A60FC577D4 654-C13A37B5490 654-E99056DB392 | 654-3D1F2666FF8 | – | – | – | – | – |
| SN | Senegal | S1@2017 | W02 | W02 | S3@2015 | S4@2024 | S5@2025 | – | – | W02 | W02 | S8@2004 | S9@2024 | W02 | W02 | W02 | 686-51950F28AC0 686-D5CF31327FF S12@2024 | 686-54D0D912DCB 686-BC0AF35C99A S13@2018 | W02 | – | – | – | – | 686-10353C6F4B6 S15@2025 | S16@2025 | S17@2009 | S18@2024 | – | S9@2024 | – | 686-DE3A4D9942A 686-F55BC533294 686-6BA65067CF0 686-665934E6875 S19@2015 |
| SL | Sierra Leone | S1@2013 | W02 | S20@2008 | W02 | W02 | W02 | 694-ECE25468477 694-2B9628DFBB7 | 694-15F4CB00D4B 694-4F0D8EEF381 | W02 | S7@2021 | – | S9@2023 | S10@2023 | W02 | CT-694-A9262EE874 694-8C9B13DCE9C S11@2011 | S12@2024 | 694-73C8CBC82D0 694-AAF45B70615 S13@2018 | 694-B4D333737BB 694-FBBB0D2CC30 694-408A048DEDC S14@2024 | W02 | – | W02 | – | 694-92128301A58 694-4D38B44F981 694-7351327A806 S15@2025 | W02 | 694-E8AAD5A6144 694-E0BC1049394 694-C6AD428A778 S17@2009 | 694-1B50E508490 694-5D68BFC6005 S18@2023 | 694-6BE88765246 | W02 | – | W02 |
| TG | Togo | S1@2014 | 768-B8E4AB920B3 768-525B1409086 768-BEA261EBBCC S2@2025 | S20@2019 S21@2023 | – | S4@2024 | S5@2025 | W02 | – | W02 | W02 | 768-B86355E1851 | S9@2023 | 768-3CE98E03568 768-DA0666604E4 S10@2023 | W02 | – | 768-8C2B1D92A81 768-01F9719A286 S12@2024 | 768-9130CA80861 768-C911CB8EB9D 768-37041797F43 S13@2022 | W02 | – | – | – | – | W02 | W02 | 768-F29C6886FB7 768-716D205359F 768-EBAAE8C532D 768-59EF81E7031 S17@2009 | S18@2023 | 768-7C5BD0CD91B S22@2004 | S9@2023 | – | W02 |
| AI | Anguilla | – | – | S21@1997 | W02 | 660-BB4EA13D0D3 660-C22AA10431A | 660-34F0E272FA7 | 660-5683A318C6A 660-1587DE46AF9 | – | W02 | W02 | – | – | – | W02 | W02 | – | – | – | 660-88C7E22C437 660-22A9258A867 | – | – | – | 660-581F5039B3B 660-1C6B92176D1 660-0E51D38C7C4 | 660-23A8A110E9A 660-0D3BC0E89B2 660-2F736EBA066 | – | – | – | – | – | – |
| AG | Antigua and Barbuda | – | 028-C95D561738A 028-A74140A6846 028-9A22291C04D S2@2025 | W02 | S3@2023 | 028-2CFEF7CE40F S4@2024 | 028-D2652F44D73 S5@2025 | 028-E44185937AD S6@2025 | – | W02 | W02 | – | S9@2025 | S10@2023 | W02 | 028-C793AF12D22 028-6E4779994DD S11@2011 | 028-EE7AAD938E4 S12@2024 | 028-774D356538E S13@2022 | 028-8A9C42A9030 S14@2024 | – | W02 | – | – | W02 | W02 | 028-8B2EA1C7655 028-0BD535F442E | 028-C0FCDCD6AFA S18@2025 | S22@2025 | S9@2025 | 028-1D5B3FE2D45 028-493CD22AB46 028-B980DFAAD10 | 028-9A7C1A2AB01 028-F016E98C6E7 028-085AEF54C68 |
| AW | Aruba | – | S2@2025 | S21@2007 | S3@2014 | – | S5@2025 | – | – | W02 | W02 | – | – | – | 533-150918C9B3A | – | S12@2017 | 533-D74D980ED85 533-B2FD2FF079D | S14@2016 | – | – | – | – | S15@2025 | S16@2025 | W02 | – | – | – | – | – |
| BS | Bahamas | W02 | S2@2025 | S21@1992 | S3@2022 | – | 044-F8339CE721F S5@2025 | W02 | 044-E5F80BFBF55 044-4C7D1EFB48A 044-70217F27CCC | W02 | S7@2021 | – | S9@2010 | S10@2023 | W02 | 044-7F91597353C 044-148450C0227 | 044-A11C195B41D S12@2024 | 044-4F5192D36DA S13@2022 | S14@2019 | 044-2B5ACB1CB4B | – | – | – | S15@2025 | W02 | W02 | 044-09ED351D730 044-5BF0EBDE87E S18@2010 | 044-3B1E1B5527E 044-EDA71E2D881 044-736A9F7CC7C | W02 | 044-C3A3F9B8ED9 | – |
| BB | Barbados | – | 052-2558A1E4FEB S2@2025 | W02 | 052-88809317F26 S3@2023 | S4@2024 | W02 | W02 | 052-705EB4CFEA9 | W02 | W02 | – | 052-D07F6E9FE74 S9@2023 | W02 | W02 | 052-F6B1EF86807 S11@2011 | S12@2024 | 052-69E8225AE7E 052-10DF76DD573 052-3EAF08E6C04 | 052-869333C8462 052-41B5CA58A52 S14@2024 | W02 | – | W02 | – | 052-5279F2E970D 052-5BD4A6F3CF9 S15@2025 | W02 | W02 | S18@2023 | 052-9DB5677000C S22@1995 | W02 | – | – |
| BQ | Bonaire | – | – | – | – | – | – | – | – | W02 | W02 | – | – | – | W02 | – | – | – | 535-D535FE49EF7 | – | – | – | – | – | – | – | – | – | – | 535-B6E530B34A2 | – |
| VG | British Virgin Islands | – | – | – | S3@2006 | – | W02 | – | – | W02 | S7@2021 | – | – | – | W02 | W02 | S12@2017 | 092-98739597B80 | 092-0C671A6CF6D S14@2024 | – | – | – | – | W02 | 092-0CF9635D7BD S16@2025 | 092-DC74D2BBCD6 092-0C671A6CF6D | – | – | – | – | – |
| KY | Cayman Islands | – | 136-C377856C72E 136-8BA691F69F1 136-798AA549955 S2@2025 | S21@2008 | 136-419E0BC8532 S3@2020 | S4@2024 | 136-9C2BCAF0A45 136-A61E512BAB2 136-16DBCBA1DAE 136-A1048AE88B8 136-69103FE5531 136-D8CA58410F3 136-FCD2388A31A 136-A5AA3D57CB8 S5@2025 | – | – | W02 | S7@2021 | – | – | – | – | 136-3A0DB763725 S11@2011 | S12@2017 | – | S14@2024 | 136-DA8CC13E0BE | – | W02 | – | 136-3E5DB3AADA0 136-9E78B70EEE7 136-71C9ACE470A 136-36E956EEC67 136-F91E2292AAE 136-A9D07E8268C 136-87E213E09C0 136-A03BBC53813 S15@2025 | 136-8E6EC8D4F4A S16@2025 | 136-929A16A79E3 | – | – | – | – | 136-C671CE9A6A2 |
| CU | Cuba | – | S2@2025 | S20@2018 | S3@2019 | – | S5@2025 | – | W02 | W02 | S7@2021 | S8@2007 | 192-0AA424DAE8D | S10@2023 | W02 | W02 | 192-0C76A39ECF4 192-C06D35D349C S12@2024 | 192-EC3486FF3D0 192-32F0D60C6B9 192-FF246592EF2 192-EA86A5BD55B S13@2022 | W02 | – | – | – | – | 192-47E43C29879 S15@2025 | W02 | S17@2009 | – | S22@2010 | – | – | 192-F61386AECD7 192-38778654D96 S19@2024 |
| CW | Curaçao | – | 531-352A6E2700D | – | S3@2007 | – | – | W02 | – | W02 | W02 | – | – | – | – | – | S12@2017 | 531-B0026CA3F1B | S14@2024 | – | – | – | – | – | S16@2025 | 531-36DE37BB1D1 | – | – | W02 | 531-2F54482457F | W02 |
| DM | Dominica | – | 212-644F189E1EC 212-17A4D8E8D65 212-CC744E339A8 212-08FECC922F2 212-AAEEA5E6912 S2@2025 | S21@1997 | S3@2023 | W02 | 212-4AFA7A4B297 S5@2025 | 212-7C09E32499A S6@2025 | 212-DB6F31A590F | W02 | 212-7424042C22D S7@2021 | – | W02 | S10@2023 | W02 | W02 | S12@2024 | 212-D4CF1A15EC5 212-9F9A91BF422 | 212-A7DAC5370AD S14@2024 | W02 | – | – | – | W02 | W02 | W02 | 212-4A0B2BFC018 S18@2010 | – | S9@2010 | – | 212-46A50DE5A4D 212-8E678A2AC33 |
| DO | Dominican Republic | S1@2013 | 214-4E8FA3E4EBE S2@2025 | S20@2008 S21@2008 | 214-4E8FA3E4EBE S3@2023 | S4@2018 | S5@2025 | 214-AFF08C2A0C2 214-0A237517BF6 214-3CC34BB751A S6@2025 | – | W02 | W02 | – | S9@2025 | S10@2023 | W02 | W02 | W02 | 214-C3A031BB710 214-DBAB8F6990A 214-48DEC772C40 214-461F26059B1 214-A5D60FE9F91 214-7049608728A 214-BEC78B8AB1B S13@2022 | W02 | – | – | W02 | – | 214-0CD288B75C8 S15@2025 | S16@2025 | S17@2009 | 214-D9449B026CD S18@2025 | S22@2008 | S9@2025 | – | W02 |
| GD | Grenada | – | 308-6BB64D45669 S2@2025 | – | S3@2023 | S4@2020 | 308-6F8E478F476 S5@2025 | 308-C6A94EC8DC8 308-D5BDD8AE0E4 S6@2025 | – | W02 | S7@2021 | – | W02 | S10@2023 | W02 | 308-DED684DBAE3 | 308-B89A26976B1 S12@2024 | 308-709D8395A24 S13@2022 | 308-0F1E8BD4DF3 S14@2017 | 308-99B637A23A0 | – | – | – | 308-CF18A6FC6C2 S15@2025 | W02 | 308-7E07D74D0C0 308-70F53D4A9F8 308-D86453209B3 | W02 | 308-ABFADD5DB5E 308-E438BAF92CE 308-B7FFDF4937E | S9@2025 | 308-77EFA10B7AF 308-F0FCD7BD827 | 308-B89A26976B1 |
| GP | Guadeloupe | – | – | 312-621290F3185 | – | – | – | – | – | W02 | W02 | – | – | – | – | – | – | 312-0D14B6F22EE | – | – | – | – | – | – | W02 | – | – | S22@2014 | – | – | – |
| HT | Haiti | S1@2017 | S2@2025 | 332-A2180ACF940 S21@1988 | S3@2023 | S4@2010 | S5@2025 | 332-B699B12DD5A 332-2D2CE4B0BDA 332-CF78F317799 332-D1B133FB1A1 | – | W02 | W02 | – | CT-332-62D60D8E71 192-0AA424DAE8D 332-C1FBD9CAA79 | S10@2023 | W02 | 332-A5918A8F8CB 332-AE8055E5CBD CT-332-62D60D8E71 332-EE1C123DC22 192-0AA424DAE8D 332-C1FBD9CAA79 | W02 | 332-CFCF8C091C5 S13@2022 | 332-B6FB7A3FEF3 S14@2024 | 332-0B1518231A6 | – | – | – | W02 | W02 | 332-B920FE6E362 332-1925AE5FE23 S17@2009 | – | – | – | – | 332-42DEC08FE00 332-3379AB8E99E |
| JM | Jamaica | S1@2016 | 388-454FC5BDB35 S2@2025 | S21@2018 | 388-26F5882C2FA S3@2023 | S4@2024 | W02 | – | – | W02 | W02 | 388-6455F56DB87 388-9F852BA60E5 388-86369B6DFF6 | S9@2024 | S10@2023 | W02 | W02 | 388-47F14C34125 S12@2024 | 388-2F369A6C22F 388-ADA2ECBCAE1 S13@2022 | 388-105CD8491D9 S14@2024 | – | 388-105CD8491D9 | 388-292A55B398E | W02 | 388-1415B7C1640 S15@2025 | W02 | 388-30239E5AA96 S17@2009 | W02 | 388-5E15689328F S22@2025 | W02 | W02 | 388-A50E7D7D6ED 388-5220880CE37 |
| MQ | Martinique | – | – | – | – | – | – | – | – | W02 | W02 | – | – | – | – | – | – | – | – | – | – | – | – | – | W02 | 474-B7D8BD73EA9 | – | – | – | – | – |
| MS | Montserrat | – | 500-E715E75721E | 500-77466858161 | 500-19355C80697 | – | – | 500-158CC5A72CA | – | W02 | W02 | – | – | – | W02 | W02 | – | 500-4BDCEB53D31 500-F5B3614D1A8 500-B43DCEFADD2 500-E2E4699350B | 500-BDA608165EC | – | – | – | – | – | W02 | 500-A95B4C455FD 500-39B5755909E | – | – | W02 | – | – |
| PR | Puerto Rico | W02 | W02 | W02 | S3@2023 | S4@2020 | S5@2025 | – | – | W02 | W02 | – | – | W02 | W02 | W02 | W02 | – | W02 | 630-98E4684D48E | – | – | – | 630-5B1AE6867E2 S15@2025 | W02 | S17@2009 | 630-0E4D5346A49 | S22@2005 | W02 | W02 | 630-B4833E1B41B S19@2015 |
| BL | Saint Barthélemy | – | – | – | – | – | – | – | – | W02 | W02 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| KN | Saint Kitts and Nevis | – | 659-A96D6883791 S2@2025 | – | 659-493166C9CFC S3@2023 | W02 | 659-D45629674E4 S5@2025 | 659-32A641ADE6F S6@2025 | 659-AEACEC2FB0B 659-E669E8252DE | W02 | W02 | – | S9@2010 | S10@2023 | W02 | 659-28B8781459D S11@2011 | 659-92061C40F71 S12@2024 | 659-8F34CA0F854 659-FC70E03DED5 | 659-BB748E978A1 659-9C87F0CC087 S14@2017 | – | W02 | – | 659-B5E01D16B90 | 659-F32F72A9412 S15@2025 | S16@2025 | – | S18@2010 | – | S9@2010 | – | – |
| LC | Saint Lucia | 662-79BC85481BB | 662-AD38EBF31C5 662-EAD7E760715 S2@2025 | – | 662-A2AF4EE7A28 662-A8DB7E46023 662-910C78FC39A S3@2023 | W02 | S5@2025 | 662-D24087A4002 S6@2025 | W02 | W02 | W02 | – | S9@2025 | S10@2023 | W02 | W02 | 662-833EC1EF5A1 S12@2024 | 662-D9C76FD0DC8 662-85A554CE074 CT-662-B2A32474EE | S14@2024 | – | – | – | – | 662-430EE70A2CD 662-612032FF716 S15@2025 | W02 | W02 | W02 | 662-7B16226AE3F 662-5FA7809EB19 | 662-1D613A3D61C 662-E131687C588 S9@2025 | 662-B66210C3154 | 662-74460A09D37 |
| MF | Saint Martin | – | – | – | S3@2016 | – | – | – | – | W02 | W02 | – | W02 | – | – | – | – | – | S14@2024 | – | – | – | – | – | S16@2025 | – | – | – | – | – | – |
| VC | Saint Vincent and the Grenadines | – | W02 | S20@2009 S21@2000 | 670-94676DBEAA0 670-E36E9D2882B 670-9DE93B80E4C S3@2023 | S4@2020 | S5@2025 | W02 | – | W02 | W02 | – | S9@2025 | S10@2023 | W02 | W02 | S12@2024 | 670-382B7187A96 | 670-A5F08F19D4A S14@2018 | 670-D9921DFC772 | 670-85B12E88E7D 670-6171CA9DD9B | – | – | 670-420E58AB105 S15@2025 | 670-880DBD47DAF S16@2025 | 670-EBFCD82E924 S17@2009 | 670-4AF6F564B14 S18@2025 | 670-486F25983A0 S22@2008 | S9@2025 | 670-27C6A8C26DE 670-0A6C445614A 670-B581479C4CB 670-8E6B6FFCBF2 | – |
| SX | Sint Maarten | – | – | – | – | S4@2021 | – | 534-97E587E0862 S6@2022 | – | W02 | W02 | – | – | – | – | – | – | CT-534-18EB06EBA4 534-65BED20A55D | 534-CC6A34E7C27 534-7930A15AD15 S14@2017 | – | – | – | – | – | W02 | – | 534-022B90BEBE2 | – | – | – | – |
| TT | Trinidad and Tobago | 780-3EB904A91A2 S1@2017 | 780-40D8987DA89 S2@2025 | W02 | 780-93BAED6E96E 780-4FE26F99E9E S3@2022 | W02 | 780-4D0A9FC8C05 S5@2025 | 780-4F1FE646A12 S6@2024 | – | W02 | W02 | – | S9@2025 | S10@2023 | W02 | W02 | S12@2024 | 780-E6FAEC728EA 780-E5E3133E707 780-94EDECD5BBC S13@2022 | S14@2024 | 780-1898067E6A3 | – | – | – | 780-C145EC4E350 780-EAA0FB68F79 780-21930B5C029 S15@2025 | W02 | W02 | S18@2025 | 780-C145EC4E350 780-84D2A0928C2 780-72230FFFFF9 S22@2006 | 780-BB1C1E4A42A S9@2025 | 780-12C2482DCE9 | 780-39016E46B23 780-E9DD75EB42A 780-1AAD89A936B 780-E74BF382D8B 780-C4F7898B91F 780-3E62E5A09CF 780-EC2BD7D79DC 780-E9EB68FB495 S19@2022 |
| TC | Turks and Caicos Islands | – | 796-FAF748F0642 796-CFF11A04699 796-2F3BF5B4973 796-ECF28604475 796-523DFE0CF97 | – | W02 | S4@2024 | – | W02 | – | W02 | W02 | – | – | 796-83CB7474851 | 796-FB716813C90 | S11@2011 | 796-534A0B3051F S12@1990 | – | S14@2024 | – | – | – | – | – | W02 | 796-2E8B36551AA | – | 796-A960B1EAA0B | – | – | – |
| VI | United States Virgin Islands | – | S2@2025 | – | 850-A01E6A860E4 S3@2012 | 850-D0E110F1F02 S4@2024 | S5@2025 | – | – | W02 | W02 | – | – | W02 | 850-10716D8796D | – | S12@2017 | – | W02 | 850-42E17158183 850-2D527B5CE19 | – | – | – | S15@2025 | W02 | – | – | S22@1995 | – | – | – |
| BZ | Belize | – | 084-387D426650B 084-819CE45E213 084-A8663126A41 084-FE7C17186CE S2@2025 | S20@2012 S21@2012 | W02 | S4@2024 | W02 | 084-A352E51688A S6@2024 | – | W02 | 084-630217D8DF9 S7@2021 | – | 084-8A60FEC7391 S9@2025 | S10@2023 | W02 | 084-F9291E6E0F1 084-D1DCE2450E4 084-5597B584F72 | S12@2024 | 084-79E4E7863D5 084-4FCC9A22F3D 084-0BEDD7AFEBD | 084-90C75D73D83 084-EA506C78C16 084-51A857B48FA S14@2024 | W02 | – | – | – | 084-6FE84312897 S15@2025 | W02 | W02 | W02 | 084-811FDD3E88D 084-92ECAC26B15 S22@2022 | S9@2025 | 084-6F6716DD41A 084-34D5987EA7A 084-E3C549B222D 084-4AF951AF447 | 084-F738C4FD448 |
| CR | Costa Rica | – | 188-62657B1142F 188-8767FC6022E 188-25D7939785F S2@2025 | 188-4305B0AC357 188-D6ED63AA398 188-59DE051CFF8 S20@2020 S21@2020 | S3@2023 | S4@2024 | W02 | 188-584EA14F52A 188-7D1C5FD5B78 S6@2025 | – | W02 | S7@2021 | S8@2001 | 188-31FF5075137 188-D1B494EE2E0 188-5035868AC6A S9@2023 | 188-41A866DDD5D 188-713113B8EAE S10@2023 | W02 | W02 | W02 | 188-77C0E102AC0 188-5F4A6EFC11F 188-4137C727A78 188-C179577276E S13@2022 | 188-B15E893F602 188-7DB3684681E S14@2024 | – | – | – | – | 188-C8C5AC38A23 188-A8DDAB65645 S15@2025 | W02 | S17@2009 | S18@2023 | 188-AE6506AA4EF S22@2025 | S9@2023 | – | W02 |
| SV | El Salvador | W02 | W02 | W02 | S3@2022 | S4@2024 | W02 | S6@2024 | – | W02 | S7@2021 | S8@2003 | S9@2023 | W02 | W02 | W02 | W02 | 222-77EA63F3EC0 222-EFFD6F805F2 222-C303898E36A 222-C7E023FB12C S13@2022 | 222-18DD537DDD1 222-C96C3ABC7B0 S14@2024 | 222-E9765870647 | – | – | – | W02 | W02 | W02 | S18@2023 | S22@2010 | S9@2023 | 222-DB4D108E491 | W02 |
| GT | Guatemala | W02 | W02 | W02 | S3@2023 | W02 | W02 | W02 | – | W02 | S7@2021 | S8@2004 | S9@2025 | 320-E1CA475546D 320-3CDBF72F091 S10@2023 | W02 | S11@2011 | 320-6661469420E 320-2DA077CA0DB 320-06CAC9CA0C0 320-8E213396DB1 320-91EFAB35EB8 S12@2024 | 320-BE3B0566290 320-94FD093B212 S13@2022 | 320-B93ECD414BE S14@2024 | – | W02 | – | – | S15@2025 | S16@2025 | W02 | S18@2025 | S22@2022 | S9@2025 | W02 | W02 |
| HN | Honduras | W02 | W02 | W02 | S3@2023 | S4@2024 | W02 | W02 | – | W02 | S7@2021 | W02 | S9@2016 | S10@2023 | W02 | 340-16A5D7D6B4B 340-032243FC035 S11@2011 | 340-42BD2F5057E 340-DEC2F646A3E 340-D32F30EDAEC S12@2024 | 340-B69FD35F8B5 340-5EAAFBA1DA5 S13@2022 | 340-03E0C1D5B5D 340-77A62F7E4EC 340-811BD9F354B S14@2024 | – | – | 340-EF2DA20DE70 340-05BC85E0F73 | – | W02 | S16@2025 | 340-1A685575447 S17@2009 | W02 | 340-107D9017EA8 S22@1998 | S9@2016 | – | S19@2019 |
| MX | Mexico | W02 | W02 | W02 | W02 | S4@2024 | 484-BBF303A1B5C 484-999CB89F514 S5@2025 | 484-4CD75CBC215 S6@2025 | 484-6BC810A3431 | W02 | W02 | 484-F054CAF6B50 484-ECC317C9954 | S9@2023 | W02 | W02 | W02 | W02 | 484-DDC9AB9090D 484-E91AF5EE798 484-FE1B826A26D S13@2022 | S14@2024 | 484-B43A1317B44 | 484-800D1461DC2 | – | 484-150339CA9E8 | W02 | W02 | W02 | S18@2023 | S22@2025 | W02 | – | W02 |
| NI | Nicaragua | S1@2012 | 558-909CD8E9009 558-D6744F0247F S2@2025 | S20@2020 S21@2004 | S3@2021 | – | W02 | W02 | – | W02 | S7@2021 | – | S9@2016 | S10@2023 | W02 | S11@2011 | W02 | 558-14DC3B69D31 558-BE38C7EEA8A S13@2022 | 558-0512BCA0380 | – | – | – | – | 558-26890F82BE9 558-486B9AF2CDB S15@2025 | W02 | W02 | CT-340-E83E2030BF 558-005EDCD8D66 558-8E2D8ECFA52 558-46440042AF9 S18@2016 | 558-AD6ABBEB6A1 S22@2010 | S9@2016 | W02 | W02 |
| PA | Panama | W02 | W02 | W02 | W02 | S4@2022 | W02 | 591-EE32875A763 591-94FCE28AF42 591-23605A092DC S6@2025 | W02 | W02 | W02 | 591-F1722FDE621 S8@2000 | S9@2025 | S10@2023 | W02 | W02 | 591-454EF424870 S12@2024 | 591-1A66B58EF14 591-67E5E19DB75 591-345FDC4D1F3 591-1498D4267B2 591-4FE618E22D1 S13@2022 | S14@2024 | – | 591-25F0619D234 | W02 | – | S15@2025 | W02 | 591-A38F02326D8 S17@2009 | S18@2025 | 591-8B31557FB9F S22@2024 | S9@2025 | – | 591-C114F5E5F00 591-63315AB3BB5 591-8F6428C16E8 S19@2024 |
| AR | Argentina | – | W02 | W02 | W02 | S4@2024 | W02 | W02 | – | W02 | W02 | W02 | W02 | S10@2023 | W02 | S11@2011 | 032-43AA9E2EC35 032-9E6E01D0384 S12@2024 | 032-A1F15B64EE3 S13@2022 | 032-1D0C451FB81 S14@2016 | W02 | 032-6BB0EE6FB1C 032-351B73BB300 | W02 | 032-B9C47AB0C46 | 032-979ABFDB863 S15@2025 | W02 | S17@2009 | S18@2017 | S22@2025 | S9@2017 | W02 | W02 |
| BO | Bolivia | S1@2016 | 068-669A77D66F6 068-8CBE49EE015 S2@2025 | S21@1999 | S3@2023 | S4@2023 | W02 | 068-2784F9D2A66 068-C54F779031C S6@2024 | – | W02 | W02 | 068-57FCB61AF10 068-58F1B53A2F8 | S9@2025 | 068-40938BB4072 S10@2023 | W02 | S11@2011 | W02 | 068-397EAE7E9B0 068-AA2EB4CFD4E S13@2022 | 068-6880AF77120 S14@2024 | – | – | 068-E39D343D7CE | – | S15@2025 | S16@2025 | W02 | S18@2025 | S22@2025 | S9@2025 | – | W02 |
| BV | Bouvet Island | – | – | – | – | – | – | – | – | CT-074-6A20758A37 | W02 | – | – | – | – | – | – | 074-66EE82DBB55 | – | – | – | – | – | W02 | – | 074-2DC51D64722 074-BB40B45820B | – | – | – | – | – |
| BR | Brazil | – | W02 | W02 | S3@2023 | S4@2024 | S5@2025 | W02 | – | W02 | W02 | 076-BC1E3EA545D S8@2007 | 076-0A3C118150C 076-135ED26D955 S9@2025 | W02 | W02 | 076-907F5069598 S11@2011 | 076-974FBCA2455 076-A56B552E394 076-19CEEBFAAFE S12@2024 | 076-3EE86A89557 S13@2022 | 076-FBC24ECECCA S14@2024 | – | – | W02 | – | W02 | W02 | 076-7B50465EA47 S17@2009 | S18@2025 | 076-7AD709F1AA0 S22@2025 | S9@2025 | – | 076-FBF12CD6715 076-1CCE62D2517 S19@2014 |
| CL | Chile | – | S2@2025 | 152-DDF5E5D0C67 152-AE44767DEDA S20@2018 S21@2024 | S3@2023 | S4@2023 | W02 | 152-7D7D3067EF4 S6@2025 | – | W02 | S7@2021 | S8@2021 | W02 | W02 | W02 | S11@2011 | 152-26B88F87291 152-B855A721DE0 152-56440930877 S12@2024 | 152-095E125A681 152-96DE66CBF5F S13@2022 | 152-EBBCD586001 152-A489F6B2C3A S14@2024 | – | W02 | W02 | – | 152-928F9E77ED8 152-36D6C0CCECE S15@2025 | W02 | 152-7F651479CA3 S17@2009 | S18@2025 | 152-CD09414AA3B S22@2018 | S9@2025 | – | W02 |
| CO | Colombia | S1@2015 | W02 | W02 | 170-9631FEAB845 S3@2023 | S4@2024 | 170-D839030DB9A 170-B8147EDE71F 170-F7FD16B2E7F S5@2025 | S6@2025 | – | W02 | S7@2021 | 170-ED6FAEF1A2E | 170-9503C965FF1 S9@2023 | W02 | W02 | S11@2011 | 170-5DFE87FD1D7 170-4F8E6C60014 170-918E57E6210 170-AEB043F41AA S12@2024 | 170-4F8E6C60014 170-32CC0D2D1A1 170-3FB6320DDE1 170-6853D82774B 170-9503C965FF1 S13@2022 | 170-84BF12E2A99 170-0F08CAB6FEE 170-FBCC3E0B5C6 170-4F17D8D9D96 170-60E089C84A9 S14@2024 | – | W02 | 170-CE60F605ECE CT-170-E48BE11E8A | – | W02 | W02 | 170-19535D3ED38 S17@2009 | S18@2023 | W02 | S9@2023 | W02 | W02 |
| EC | Ecuador | S1@2011 | W02 | S21@2012 | 218-5DDC45C895B S3@2023 | S4@2024 | W02 | S6@2025 | – | W02 | S7@2021 | 218-9BB296F7FB8 218-D86B895A9A0 218-AE828F7211B 218-7F4E25FDCC9 S8@2000 | 218-C255BFA4A84 S9@2024 | S10@2023 | W02 | S11@2011 | W02 | 218-4EC2FDC629D S13@2018 | 218-0456E1E817E 218-4BB54FE9494 S14@2024 | – | – | W02 | – | S15@2025 | W02 | S17@2009 | 218-B2690C897C6 S18@2024 | S22@2023 | S9@2024 | – | CT-218-9911896910 218-F4D4E65A2F6 218-735786B62B1 218-323AC4C163F 218-ADA986F5D6D 218-3D2AAA30699 S19@2014 |
| FK | Falkland Islands | – | 238-D0977FA20D1 | – | – | 238-8383FD2C88A 238-3E2CBBBAD25 | W02 | – | – | W02 | W02 | – | – | 238-701A863D780 | – | – | W02 | – | 238-8D629F99DC9 | 238-57A6D64982E | – | – | – | 238-F567686C0A9 238-0EAE9755229 238-995892EE564 238-501D84EBBE1 238-E82BC15F754 238-B9EC272D81E | 238-9699D86AA0B 238-E7F168C756D | – | – | 238-E61A2AC7FC4 | – | – | – |
| GF | French Guiana | – | – | – | – | – | – | – | – | W02 | W02 | – | – | – | – | W02 | – | 254-8EEC95CDEA3 | 254-7B6F75A9A40 | – | – | – | – | – | W02 | 254-8143AC4EEF4 | – | S22@2014 | – | – | 254-772B0B8929F |
| GY | Guyana | – | 328-92A72756C71 328-DB05556ECC8 S2@2025 | S21@2007 | 328-03F3378022E 328-9DB956E9FD8 328-7215819900C 328-15FD42334A7 328-92A72756C71 S3@2023 | S4@2024 | W02 | W02 | – | W02 | W02 | – | S9@2010 | S10@2023 | W02 | 328-1548B6644F7 328-AEC7A8463BD 328-E3241ED2725 | S12@2024 | 328-40F20073D2F 328-3ACC35859DE S13@2022 | W02 | – | – | – | – | W02 | W02 | W02 | S18@2010 | 328-CDFD3007672 328-5D8163C1A32 328-DAB74683133 328-C5F9BA2B494 S22@1999 | S9@2010 | – | 328-563D1FCA23A 328-A09327D8578 328-41C059B7E8D 328-ADF3EDF9AC1 |
| PY | Paraguay | S1@2008 | 600-F07A34045AF 600-0546C6FDDE5 S2@2025 | S20@2016 | S3@2023 | S4@2024 | W02 | W02 | – | W02 | S7@2021 | S8@2000 | S9@2023 | W02 | W02 | S11@2011 | 600-B2CFC450F0E 600-DAF10476757 600-0C1BD80A0A4 600-1E17A0C4B8A S12@2024 | 600-1F364AD12C5 600-B5233FE5F4C 600-72B783E1B6F S13@2022 | 600-3CE79936196 600-5AF5275025E S14@2024 | – | – | W02 | – | S15@2025 | W02 | W02 | S18@2023 | – | S9@2023 | W02 | W02 |
| PE | Peru | S1@2016 | W02 | 604-3C074B9D769 S20@2020 S21@2024 | S3@2021 | S4@2024 | W02 | W02 | – | W02 | W02 | 604-89AE1E04CCA 604-D1A0BA187D6 604-A1EA7547E7F 604-F4EA2F75AA2 S8@1998 | S9@2023 | W02 | W02 | S11@2011 | W02 | 604-DC7B52C1AD3 604-468CCFD7B9F S13@2022 | 604-B7491C2EFD7 S14@2024 | – | 604-1D35D05C23A | W02 | 604-4EA312D1F0A | 604-F396B183A11 S15@2025 | W02 | S17@2009 | S18@2023 | S22@1996 | S9@2023 | W02 | W02 |
| GS | South Georgia and the South Sandwich Islands | – | – | – | 239-9862F885AC1 | – | – | – | – | W02 | W02 | – | – | – | – | – | – | CT-239-C542789426 | 239-8A3BDB89320 | – | – | – | – | 239-FD78854B58D 239-503245B66C0 239-0325A1A02DA 239-9678E2A604B | – | – | – | – | – | – | – |
| SR | Suriname | – | 740-018AF595657 740-596E7243F63 740-71350BC9E70 S2@2025 | 740-F16D10965E5 S21@1998 | S3@2023 | S4@2022 | S5@2025 | – | – | W02 | S7@2021 | – | 740-6E028E0C146 S9@2025 | S10@2023 | W02 | – | 740-3E319299C94 S12@2023 | 740-87C7608BCAF | 740-6070905C8C2 740-1AF5BDFABA3 S14@2024 | – | – | – | – | S15@2025 | W02 | 740-58166C4D96A S17@2009 | 740-D25B5ACE14C S18@2025 | 740-D2B6756A9AF S22@1986 | S9@2025 | 740-85F903261BE | 740-06729EC45EF 740-B49915F8B6C |
| UY | Uruguay | S1@2013 | S2@2025 | 858-88F5A0553B7 S20@2018 S21@2022 | S3@2023 | S4@2024 | S5@2025 | 858-9B7E9154C3A S6@2024 | – | W02 | W02 | S8@2021 | S9@2024 | S10@2023 | W02 | – | 858-95E93E2EC8C S12@2024 | 858-F6BB7AA9B7C 858-703C3BAC6DB 858-042D1542404 S13@2022 | S14@2024 | – | – | – | – | S15@2025 | W02 | S17@2009 | S18@2024 | 858-9A19825C623 S22@2018 | S9@2024 | – | S19@2024 |
| VE | Venezuela | – | W02 | 862-8BBD9B051E5 S20@2016 S21@2002 | S3@2022 | – | S5@2025 | – | – | W02 | S7@2021 | S8@2006 | 862-515AD076561 S9@2010 | S10@2023 | W02 | W02 | 862-6915E2FED1C S12@2024 | 862-23F71A1EFD1 862-FF0D012E0B3 862-603F75F528D S13@2022 | S14@2024 | – | – | – | – | S15@2025 | S16@2025 | S17@2009 | S18@2010 | W02 | S9@2010 | 862-4E58D68302E | 862-0E4262C4509 862-6915E2FED1C S19@2023 |
| BM | Bermuda | 060-858002BA868 060-E4701ED50C8 060-79BBB9CC423 | S2@2025 | 060-BFA827B3380 S21@1997 | W02 | 060-AF7239D4491 060-4101C99F2D6 060-3F61412F6EB 060-F16A73E903E 060-DC980DC6D7A 060-60BE644FD05 | 060-08D83532A34 060-8EFBAE48FEC 060-6536CE2E12B 060-0F7C54140AF 060-C1473BEA173 060-1991F9E5D85 S5@2025 | 060-0FAF0A41D2A | – | W02 | W02 | – | – | 060-F3E9732B2EC S10@2023 | W02 | 060-7C8BA015A6D | S12@2017 | 060-B10A59882F3 060-1484FD5F7A3 | S14@2024 | W02 | – | W02 | – | W02 | W02 | 060-C716A924AFA 060-F45A954117E | – | 060-41EB486A776 060-CB40D4DDFC7 S22@1995 | – | – | 060-760FF1071BB 060-F52B9A6F81F 060-5CB420BF065 060-1D8CB4D23B6 060-F295DA4793F |
| CA | Canada | – | 124-D2F5109ECD9 S2@2025 | W02 | W02 | 124-5FF5902396D S4@2022 | S5@2025 | S6@2025 | 124-DF5D786F00E | W02 | S7@2021 | S8@2021 | S9@2024 | 124-9E5EDD5F043 124-E1073C610DF S10@2023 | W02 | S11@2011 | 124-B745CC956A9 124-D6F1C72C4EF S12@2024 | 124-4A4D1DCAD5E 124-4753E346FAA 124-29BC0A6442E S13@2022 | 124-A18EE6A9D03 S14@2024 | 124-449A7389C1F | W02 | W02 | – | S15@2025 | S16@2025 | 124-B8FA62D099C S17@2009 | 124-EBA58C49EF8 S18@2024 | 124-C14DA0B0070 124-06F8B89B223 124-A3616905138 124-9E03E6159B3 124-3A67A33A826 S22@2014 | W02 | – | W02 |
| GL | Greenland | – | S2@2025 | – | 304-EB3EB18580A S3@2016 | – | S5@2025 | – | – | W02 | S7@2021 | – | – | S10@2023 | – | – | S12@2017 | 304-2F26D4587ED 304-7806377B149 | 304-D21DC68289B S14@2024 | – | – | – | – | 304-0DD7C9715A7 304-D6694A722BA S15@2025 | S16@2025 | 304-E6279E86DFE 304-E69A22B8499 | – | – | – | – | S19@2004 |
| PM | Saint Pierre and Miquelon | – | – | – | – | – | – | – | – | W02 | W02 | – | – | – | – | – | – | 666-650ED768D2A | 666-2F29AF264B9 | – | – | – | – | – | – | – | – | – | – | – | – |
| US | United States | W02 | 840-318F2FFF96D S2@2025 | W02 | W02 | – | W02 | W02 | – | W02 | W02 | S8@2021 | S9@2024 | S10@2023 | W02 | 840-1A5FB8755A9 840-94DF98EB20B S11@2011 | S12@2024 | 840-A532172ECF0 840-67A36B3C140 S13@2022 | 840-3188EE0963A S14@2024 | 840-0FB9CD24163 | 840-6E221EF0530 840-656709BB198 | 840-473D681461B 840-BE1E11EF7AC 840-674E289DEB8 | – | S15@2025 | 840-9B60BE101BB 840-C64BBA026C7 840-B383465E4A0 S16@2025 | 840-E05BD1EB227 840-41D6025AD33 S17@2009 | 840-41D6025AD33 S18@2024 | 840-D49EA0A3B94 S22@2024 | W02 | W02 | 840-6CE2ACDAF61 840-A720E223BA7 840-A553FE3B13F S19@2022 |
| AQ | Antarctica | – | – | – | – | – | – | – | – | W02 | – | – | – | 010-E83E07AA13F 010-1F0DB02FA58 | – | – | – | 010-99904EEAD8F 010-D8BA6FC10CB | – | – | – | – | – | 010-44A2109D0FE | – | W02 | – | – | – | – | – |
| KZ | Kazakhstan | – | 398-710DE64AA22 398-AA5D6A35E26 398-CA172797956 398-5BB18DB75F6 398-9538352B10A S2@2025 | S20@2012 | S3@2022 | S4@2024 | S5@2025 | 398-1DBC5F57EA4 S6@2025 | – | W02 | W02 | S8@2021 | 398-605BF081495 S9@2024 | 398-8170344159A 398-9D934DC649A S10@2023 | W02 | 398-D32039E9678 398-1F932BC950E 398-9C7976A15F4 | 398-D968486DAA5 398-8D793279814 398-C455BB2707A S12@2024 | 398-ED0F4E61CC3 398-25DA30EB5AD S13@2022 | S14@2024 | – | – | – | 398-8CB95F669A3 398-CF33ACE7091 | S15@2025 | W02 | 398-D4E07752B87 398-F068417E440 S17@2009 | W02 | 398-AB97BF028D1 398-DE99A3C626C 398-F14E1574EFF 398-1593EB97200 398-BE8B92B4AED S22@2025 | S9@2024 | 398-D9CAC5403FB | W02 |
| KG | Kyrgyzstan | S1@2012 | 417-7BEDF0E9CA6 S2@2025 | – | 417-1D981E3EED9 S3@2020 | S4@2024 | 417-69C6C34CF11 417-40FC2E01F07 S5@2025 | S6@2025 | – | W02 | W02 | S8@2021 | S9@2023 | S10@2023 | W02 | 417-7B00BCB0519 417-8A0FAA37EA7 417-480D6F333DC | 417-C08CC6DD683 417-8FBB0686C96 S12@2024 | S13@2022 | 417-9341DA9B22D 417-EED7D484C58 S14@2024 | – | – | – | W02 | S15@2025 | S16@2025 | 417-A6DFEF101B8 S17@2009 | S18@2023 | S22@2015 | S9@2023 | – | – |
| TJ | Tajikistan | S1@2017 | 762-90BB0E2D7A9 S2@2025 | – | S3@2020 | S4@2018 | 762-9ABD6DE1D2F S5@2025 | 762-3AF396FD6D2 762-67EF94BA925 S6@2021 | 762-688822D2161 762-1A613F3F3C8 | W02 | W02 | S8@2021 | S9@2024 | W02 | W02 | 762-5CA5AFB1347 762-681A67C358B 762-F643B532491 | 762-DF01331EA08 762-11DBDB57C9C S12@2024 | 762-05AD98BBDAF 762-779029B13B6 762-DDBFAAF2A21 S13@2022 | 762-E8456DFFED4 762-834F4378F20 762-F2BDAAEB0EE 762-48033CAF05F 762-AB958C035CC S14@2024 | – | – | – | 762-0A1B4BB42A8 | S15@2025 | W02 | 762-CE3D3C9F474 762-5742A78A565 S17@2009 | W02 | 762-3EA84D8DE56 | S9@2024 | W02 | – |
| TM | Turkmenistan | – | 795-1E7129D1B8A 795-8BB541522F8 795-A9336DD78C4 795-9A805326C85 795-A2D765EB106 795-2A6DEB5CDE3 S2@2025 | – | S3@2015 | – | 795-4E15CAD9AC6 795-2CC7CF2C953 S5@2025 | 795-1C29225FB28 | 795-C250C24831E 795-72388523FB2 | W02 | W02 | W02 | S9@2024 | S10@2023 | W02 | 795-8AC8AECCDE6 | 795-360994E039E S12@2016 | 795-EB9606F1D6E 795-E195CD146A3 S13@2018 | 795-435A858794C 795-DEBA9061DCB 795-360994E039E 795-3E36DDD2A03 S14@2024 | – | – | – | 795-F034A032D59 795-B4DC19BD144 | 795-F135BFB1474 S15@2025 | W02 | 795-08AFED9D960 S17@2009 | 795-034E0112942 S18@2024 | S22@2024 | 795-B4FF31A7900 S9@2024 | 795-B4FF31A7900 | W02 |
| UZ | Uzbekistan | – | 860-924BB8C9D03 S2@2025 | – | 860-1D939D1A4CB S3@2021 | S4@2024 | W02 | S6@2024 | 860-39AFF433B90 860-57BACEBC0FF | W02 | – | S8@2021 | 860-C472D42E896 S9@2024 | 860-D964A603C7C 860-21C6DDDD256 860-467811520F8 860-15CB90EE491 S10@2023 | W02 | – | S12@2024 | 860-8652FFCB42D 860-5454D8F6DEC S13@2022 | 860-05ACE22D35C 860-7665DD81410 S14@2024 | – | – | 860-7640E483B19 | 860-2743D8F26B5 860-0FEF30C07AC | 860-2A9C8067231 860-2D06FC43B8E S15@2025 | W02 | 860-ED8BBE186FF 860-1C2A469ED69 S17@2009 | 860-89E7F122AFE 860-1C2A469ED69 S18@2024 | S22@2024 | S9@2024 | – | 860-9B57C090B12 860-4EA39AAD431 860-58EBEA14CA3 860-6D7AC862A38 S19@2024 |
| CN | China | – | W02 | S20@2017 | S3@2020 | S4@2024 | W02 | S6@2024 | W02 | W02 | S7@2021 | 156-F7271939F1F 156-168FB1542A6 S8@2021 | S9@2024 | 156-0D1016C1AD8 S10@2023 | W02 | 156-6A3A196A138 156-A2B30105FA7 156-44EA66CEAB1 | S12@2025 | 156-060EE1303D7 S13@2022 | 156-B8BBE4EEE0F 156-0C4F1126F5C 156-838FDA9FF0D S14@2024 | – | – | – | W02 | S15@2025 | W02 | S17@2009 | 156-AFAF1CC9302 S18@2024 | W02 | S9@2024 | 156-1F3564BBE39 | 156-13C865FD66B 156-D6596385102 S19@2023 |
| HK | Hong Kong | – | 344-4BBE2071866 344-B212DB4B97F S2@2025 | W02 | 344-D920035B03B 344-E143F5A3600 344-B1FC44B9D92 S3@2023 | 344-FA73B2C53D4 344-26F39090A04 S4@2024 | W02 | W02 | – | W02 | S7@2021 | 344-8C50F50B8A8 344-0A38891E207 S8@2021 | 344-203228CA3E7 S9@2023 | 344-BFE463F1979 344-FC8E28938F1 344-A721332F408 344-6F71F78DCFE 344-9865EC6D045 | – | W02 | 344-E7944A122C8 344-6B8A8CF3D25 344-B8E0E152A41 S12@2024 | 344-E82641B8D76 344-D19CF6D0CA0 S13@2022 | W02 | 344-22E89F28558 | W02 | – | – | 344-187B9A57732 344-755EFA621C6 344-0B5A0DA6796 344-9DA9ECAA5FA 344-1A855CC731C 344-13FE2D86309 344-70A235DAE80 S15@2025 | W02 | S17@2009 | S18@2023 | 344-CF477651D77 344-CAF7657F0A3 S22@2015 | W02 | – | 344-60A416D36BB S19@2024 |
| MO | Macao | – | 446-2F0751E135E 446-4838E6D27F5 S2@2025 | – | 446-942EDEA6778 446-91D99199F00 S3@2023 | W02 | S5@2025 | 446-C5B882408DD 446-0C48B8535CE S6@2025 | – | W02 | – | – | – | 446-2D9F3E25F3B 446-6725D69BCC5 | 446-6725D69BCC5 | – | S12@2024 | 446-A73EBDCB5C4 446-112E8C2A17E | W02 | – | – | – | – | S15@2025 | 446-707330AF0BA 446-89CBACDB451 446-A8159741772 446-1E93893B338 446-5836C56BF8C S16@2025 | 446-67E46105A99 | – | 446-7E18B8E15E5 S22@2016 | W02 | – | S19@2024 |
| KP | Democratic People's Republic of Korea | – | 408-D369BA92FB0 408-E9EA199F414 S2@2025 | – | – | – | 408-FC049EEAC8D S5@2025 | – | 408-40C480B6AED | W02 | 408-3CB552D3B40 408-64DB3B7D9CD S7@2012 | S8@1999 | – | S10@2023 | W02 | 408-3DE3010D5F4 | 408-996FB4AB8DE S12@2004 | – | 408-0F3B99C51E2 408-9A0024B66A2 408-96DA50F2541 408-246A27CB5D3 408-3DE3010D5F4 408-5003D8EAFD9 408-F75590CE26E S14@2023 | – | – | – | – | S15@2025 | S16@2025 | 408-E392779A082 S17@2009 | – | – | – | – | 408-996FB4AB8DE |
| JP | Japan | – | W02 | W02 | 392-71CE66DE8A2 392-EE7644DED10 392-C997CACA660 S3@2023 | S4@2024 | W02 | S6@2022 | 392-705A3B2C91A 392-6DFEBB15E2A | W02 | W02 | S8@2011 | S9@2025 | 392-B613A6974EB S10@2023 | W02 | 392-A0AA232EDF1 CT-392-E731CD17A8 S11@2011 | 392-DFCA6CA3560 S12@2024 | 392-BD388654ADE 392-9390506CDCC 392-5AC404C52E9 392-7CEB7F0F116 S13@2022 | S14@2024 | 392-EDA9C265777 392-ADCED2CFEE9 | – | 392-17C8B4C2894 | 392-B79BF592080 392-17C8B4C2894 | W02 | W02 | W02 | 392-DCE7BF3ADDB S18@2025 | 392-212E902F60F 392-4E7FF7F8B6C S22@1990 | W02 | – | S19@2023 |
| MN | Mongolia | 496-3010454AA6D 496-CD7F611A81A S1@2017 | 496-1E240C67992 S2@2025 | S21@2024 | 496-F4E3CD479B2 496-C512027A28F S3@2023 | S4@2024 | 496-FB2651A03B4 S5@2025 | 496-77D12FD51BF S6@2025 | – | W02 | W02 | W02 | 496-41F994437F7 496-2109E5742D8 S9@2025 | 496-EF7DF5D8AB2 S10@2023 | W02 | W02 | 496-DE68433D857 496-E4FB17837FF S12@2024 | 496-E2F5B6149C8 496-01B0ABF2A16 496-51CAFB9516C 496-B8A1191655A 496-4C14E69610C 496-C43A2FEE5C5 S13@2022 | 496-CF7D614E623 496-0E9B555E598 496-95D98142496 496-D10159328C1 S14@2024 | – | – | – | W02 | 496-BD5933D6001 S15@2025 | W02 | 496-6D04E1B69CF S17@2009 | S18@2025 | W02 | S9@2025 | W02 | 496-0DABF19524D 496-04F135ABF71 496-8E4D04004B4 S19@2022 |
| KR | Republic of Korea | 410-31D6D4C0D74 | W02 | S20@2019 S21@2024 | W02 | S4@2023 | W02 | 410-8461C8CFE5C 410-8B7866B6B6E S6@2023 | 410-21767FA650E | W02 | S7@2021 | S8@2021 | S9@2024 | S10@2023 | W02 | W02 | 410-F0336B6CEF8 S12@2024 | 410-BB9722B8BE4 S13@2022 | 410-3621269E6F2 410-BB9722B8BE4 S14@2024 | – | – | – | – | 410-78AC873DE86 S15@2025 | 410-63070BF44A4 S16@2025 | S17@2009 | S18@2024 | 410-D799F28DA10 S22@2024 | S9@2024 | 410-D0250254847 | W02 |
| BN | Brunei | – | S2@2025 | – | S3@2013 | W02 | W02 | 096-CD0A8278314 096-2D17A847595 S6@2022 | – | W02 | W02 | – | S9@2025 | S10@2023 | W02 | 096-49293A706D3 S11@2011 | 096-4E631A619B4 S12@2024 | 096-663D2D23C8F 096-7D32F45D07A 096-4B1182FB1EA 096-BC6F434088F S13@2018 | W02 | 096-57910928504 096-C43B9788DF2 | – | – | – | 096-7E38A0E4065 096-CC703E67CC9 096-6805D197CE7 096-3B7F5707376 096-8D2F4345DB2 S15@2025 | 096-FEE79963136 S16@2025 | 096-69DF85B9DED 096-E21368CE321 | S18@2025 | 096-30B90B7DD48 096-4587E5B8452 096-4EA5401C3C8 S22@2025 | 096-B60523AEC22 S9@2025 | W02 | S19@2022 |
| KH | Cambodia | S1@2014 | W02 | S20@2020 S21@2001 | S3@2011 | W02 | W02 | W02 | – | W02 | S7@2021 | W02 | S9@2023 | 116-4006D837AC3 S10@2023 | W02 | 116-49BE212E917 116-0A2124135C6 | W02 | 116-D8E3C25E0ED 116-BE53695FA9C 116-78D54776F09 116-2DB7EB92B91 116-122B5B5464C S13@2022 | 116-3500B79DBBE 116-6C828EAAC72 116-95D85ADE21A 116-46E99527A6B S14@2024 | – | – | – | – | W02 | W02 | 116-F071C062D8B S17@2009 | 116-D4AE36EE520 116-06DB8F90BA4 116-DF37C65EA0B 116-8C88B65DA90 S18@2023 | 116-00D459B56C6 116-91100444B91 116-882D889A2FF 116-D67F89D7B1D | S9@2023 | 116-09A3D45564A | W02 |
| ID | Indonesia | 360-C17228ED3C9 | S2@2025 | S20@2008 S21@1997 | 360-D24F7D91AD5 S3@2022 | S4@2024 | S5@2025 | W02 | – | W02 | W02 | W02 | 360-39E379AA5EA S9@2023 | 360-41B7F59131F 360-3B4DF03251B S10@2023 | W02 | W02 | 360-B0C425FB769 360-70B54509276 360-132E2FA31DA 360-8F9C3D55D59 360-324CCE36A4E S12@2024 | 360-4E7B0C50B07 360-7BEFCEAC88B 360-6EBD8A8C377 360-BB75AF1F7DD S13@2022 | 360-FBF2C69B519 360-CDC01330EDB S14@2024 | 360-D88738F51E6 | 360-4D69C6378C9 | W02 | – | S15@2025 | W02 | 360-295649148BA 360-6B4CD2B7872 360-426A049D9F1 S17@2009 | W02 | 360-C3FAA3C7960 360-5CC351151F7 360-1BA79CE46C7 360-5A3D77DB182 | W02 | W02 | 360-32C694BDA55 360-ADBB0F85018 360-D00DE57B3E0 S19@2020 |
| LA | Laos | S1@2014 | S2@2025 | – | – | S4@2024 | 418-A77D62F5803 S5@2025 | 418-1230A4CCB86 418-E9322CB5711 | – | W02 | – | 418-89D0AC1191C | S9@2024 | 418-2FB7184D5AF 418-BC7DF015EF6 S10@2023 | W02 | W02 | 418-59285A232DF 418-A379F7C45FF S12@2024 | 418-512924C0F88 S13@2022 | 418-23E5E5702E2 418-5C6C18027D1 418-914167209D7 418-71E520AA44C S14@2024 | – | – | 418-BAE826C6F61 | – | 418-86A58A7AB23 S15@2025 | 418-163801193C5 S16@2025 | 418-E8E6AFB0479 418-AA91CDCDF60 S17@2009 | 418-AA007CD7484 S18@2024 | – | S9@2024 | – | 418-2D64023B0FE 418-E45F9991301 S19@2002 |
| MY | Malaysia | 458-3EFD203A570 | S2@2025 | 458-10E65343C44 S20@2018 S21@2022 | W02 | W02 | S5@2025 | 458-2F797884621 458-0FA44AC8891 458-BEFE787D2E1 458-A6641F83AE0 458-C80CE11910D 458-1E18E925DA6 458-943F62357F3 458-F17DE76FE47 S6@2025 | – | W02 | 458-7A59258B6DD S7@2021 | S8@2021 | S9@2024 | 458-5020E49023D S10@2023 | W02 | W02 | S12@2024 | 458-943FCA62533 458-FABB899ACD1 458-64239BCF0A1 458-43E890113D2 458-139152AE0E4 458-08CAD285B2B S13@2022 | W02 | – | – | – | – | S15@2025 | S16@2025 | 458-09ED34FDCBC 458-41FD6574E21 S17@2009 | 458-09ED34FDCBC 458-41FD6574E21 S18@2024 | 458-5835CDDB4C8 458-6E162BF18A1 458-6B855C33757 S22@2017 | W02 | – | 458-AAAB6281618 458-C235583F673 458-B12AF52786C 458-A4F33838273 S19@2022 |
| MM | Myanmar | S1@2016 | W02 | S21@2008 | 104-36E7ADC45DD S3@2023 | S4@2018 | S5@2025 | 104-71A10BF0570 104-EA6B4ECAD50 | 104-A9D1A110602 104-A08F99B87C9 | W02 | W02 | 104-FD401ACBA06 S8@1999 | S9@2016 | S10@2023 | W02 | – | 104-1CC52D2079C 104-181BC7E9A26 S12@2020 | 104-4C909573C1C 104-30255F37DA8 104-195E8321063 104-EED5E171D3C 104-C9BC75B0C09 S13@2018 | W02 | 104-067D60B3278 | – | W02 | – | S15@2025 | W02 | 104-CC28124ABD2 104-B9BCEA563F5 104-D7D4B4732D9 104-6AC2F96B855 S17@2009 | 104-3888F56F2BA S18@2016 | W02 | S9@2016 | 104-2D848AE45E4 | 104-3A7327BF14D 104-1CC52D2079C S19@2023 |
| PH | Philippines | S1@2017 | W02 | W02 | 608-5B9ED26B493 608-F822E69DC4B S3@2023 | 608-D0CD6CFB2B0 S4@2024 | W02 | W02 | – | W02 | S7@2021 | S8@2016 | 608-0584C87BB9D S9@2023 | S10@2023 | W02 | 608-D286E613D51 608-C781F69A234 608-A8BB24A15D7 608-659EDA40FE7 | 608-8CAE04D931C S12@2024 | 608-A9D6D38035F 608-2B896B1801F S13@2022 | 608-36D86918819 608-460291AD391 608-E0F064F330B 608-DE9BB301AB2 S14@2024 | – | – | 608-2D9BC870C5D | W02 | 608-9404472C874 S15@2025 | W02 | 608-16A2DB7B4F7 608-3362FE905B0 608-C058448EADA S17@2009 | W02 | 608-DF4B038639C 608-E7BFAF31CDC 608-44331876B6A S22@2021 | W02 | 608-25CF56FFE5A 608-C2A4B8B4DAD | W02 |
| SG | Singapore | – | S2@2025 | 702-D0B9B544668 702-FD7D78A3351 S20@2012 S21@2022 | 702-AAB4B8EA403 702-EA2B4B4B0CF 702-851740012C8 702-A8544A8977F S3@2023 | 702-8B4EAEC20C6 702-648FD55267D S4@2024 | W02 | 702-92BFA62924B 702-9BC5359A92B S6@2019 | – | W02 | W02 | 702-8CD7FDADABB | S9@2023 | 702-D91655934FE 702-5066724B8EE 702-5A84B17F337 S10@2023 | W02 | 702-8FD8730A7EE 702-378809073C0 | 702-7CB3C0944CD S12@2024 | 702-2B75C7C96B5 702-C059E5D2529 702-B1C01C8D50F 702-B53809F7F93 702-31F7FBE2724 S13@2022 | W02 | – | 702-F264F9C7A18 | W02 | – | 702-AE2633046B9 702-0461E3B0F4C S15@2025 | W02 | – | S18@2023 | 702-84D7704C5CE S22@2015 | W02 | 702-D0438A4FA0A | W02 |
| TH | Thailand | 764-11182F794F2 | S2@2025 | W02 | 764-D3FD8A22AF8 764-3791CB39D14 S3@2011 | S4@2024 | S5@2025 | S6@2024 | 764-0311B07E053 | W02 | W02 | 764-4A886553B04 S8@2017 | 764-2E0ECC82BF3 764-11AD9E2A9C8 S9@2025 | S10@2023 | W02 | 764-44B2F48CDAE 764-757EC39B435 764-AB04A9D5C51 764-11AD9E2A9C8 S11@2011 | 764-E4CC1B75CA8 764-263EF0B62FD 764-DFBDE926DC1 S12@2024 | 764-1221C789071 764-E822621557D S13@2022 | W02 | – | 764-37DB1004BBE | W02 | – | S15@2025 | W02 | 764-9ED921AC45C S17@2009 | 764-F9CDB128F55 764-9C2C7677DE0 764-C1C833D3605 S18@2025 | 764-FDDF727124A 764-BBCA8BB0569 764-1507A58F1CB S22@2014 | W02 | 764-44D03934225 764-DBB0CE498CE | W02 |
| TL | Timor-Leste | W02 | S2@2025 | – | S3@2015 | 626-E9844F5185F S4@2022 | 626-D76AA886A89 S5@2025 | – | 626-4D01F8E0CDD | W02 | W02 | – | 626-44B0FECE91D S9@2021 | W02 | W02 | 626-AFC72A12EEB | W02 | S13@2007 | 626-22B11E085D3 626-B56CB8C4ABB 626-7E9CF1B1639 626-FC317EE031F S14@2024 | – | – | – | – | S15@2025 | W02 | 626-712C4E07CBB 626-15BDB0FDBB8 626-65797C1E72E S17@2009 | S18@2021 | 626-490A8F07833 626-342A8A2175A | S9@2021 | 626-9A694E099BA | 626-CA8BF682BF1 |
| VN | Viet Nam | 704-1934C0AF1AD S1@2010 | 704-795E9D3B90D S2@2025 | 704-6F79DAEA35F 704-697C108CEC4 S20@2018 | 704-F13C9592B8B S3@2011 | S4@2024 | S5@2025 | 704-E32661B8242 704-1AD3D0B54ED 704-7CC5F0B2ED9 704-188AC6A8642 S6@2024 | W02 | W02 | W02 | 704-A0B47157D2D 704-21747855D0A 704-DDFFD6FD40A S8@2021 | 704-922A7A24604 S9@2023 | S10@2023 | W02 | W02 | 704-8D8F9D5998A 704-C53C89FABFD S12@2024 | 704-BE1D8735135 704-CD8B6851310 704-E32661B8242 704-8D8F9D5998A 704-BF88326CE57 704-3A8346A37A7 S13@2022 | 704-0598EF85E38 704-A25EC1AC207 704-2A690ACEA75 S14@2024 | – | – | – | – | 704-AD5E0871C46 704-D90064477F7 S15@2025 | W02 | 704-C4E9BA91F7A S17@2009 | 704-34F1D29E899 704-F76095287DC S18@2023 | 704-13407214624 704-0C88BB107C2 | S9@2023 | 704-376693DEB93 704-330D6552946 CT-704-34E3C26025 | W02 |
| AF | Afghanistan | S1@2015 | 004-0888D0F6126 004-0D359DEDE5E S2@2025 | – | S3@2021 | W02 | S5@2025 | 004-D93CC12B1F0 004-159D2796F91 004-29D5BBF3420 004-A8EBE817B87 S6@2018 | – | W02 | W02 | – | S9@2025 | S10@2023 | W02 | W02 | 004-E77C44992F5 S12@2024 | 004-4127F21FBA3 004-C661554D6D5 004-78A1C9BD831 S13@2022 | W02 | – | – | – | 004-98FE3CF87E0 | W02 | S16@2025 | 004-5F8EFE167E2 004-82E528C3126 004-83B5E23424D S17@2009 | S18@2025 | – | S9@2025 | 004-81865C4C70E 004-0FFDA1DCDC4 | 004-E77C44992F5 |
| BD | Bangladesh | W02 | 050-DA3337A4B0D S2@2025 | S20@2020 S21@2000 | W02 | S4@2024 | S5@2025 | S6@2024 | – | W02 | W02 | S8@2019 | S9@2022 | W02 | W02 | S11@2011 | 050-F39D295D65D 050-803F7F408B2 S12@2024 | 050-DB0EDE03E42 050-5B848FFBEE7 050-D4748088FFF S13@2022 | 050-444E9E23DF7 050-A0427B94774 050-77D3DFD2846 S14@2024 | – | – | 050-78030B6E2A6 | – | 050-05387EF67F5 050-99B1DC32D0A S15@2025 | W02 | 050-7C046E9D925 050-690DC809082 S17@2009 | 050-D02F31A459B 050-2FB020D4D35 050-690DC809082 S18@2022 | 050-EA5F2714877 | S9@2022 | 050-5E29E36C5ED 050-281557B029F | 050-7953C3A2C8C 050-06E475212B9 050-8365FB12654 050-3E72281A7CC 050-9D76E2659CF |
| BT | Bhutan | – | 064-C85801ADB78 S2@2025 | S21@2022 | 064-00F7363A0D6 S3@2020 | W02 | W02 | S6@2024 | 064-57B3AE0010C 064-65F6A37D8FC 064-AB34FC33133 | W02 | W02 | – | W02 | 064-1AE0AE08A80 S10@2023 | W02 | 064-C2007A1C752 | 064-AD39CCED8A0 064-DAE873CF118 S12@2024 | 064-39026338561 S13@2022 | W02 | 064-2FDF5D7F5F6 064-09756E28EFE | – | – | 064-3CEF9EEBFDE 064-595C6A4EE6C | 064-A30665219A3 S15@2025 | W02 | 064-838DA8B0334 064-85F236D6C45 064-ADF01EE64E0 S17@2009 | S18@2024 | – | S9@2024 | 064-46DAC8E1D68 064-8D4FC14A49C 064-9BB56B300AF | W02 |
| IN | India | S1@2016 | 356-514F0B053D4 356-9DD9039A6E6 S2@2025 | 356-C2EEA47ED6F 356-789D761726E S21@2016 | 356-3B8CC1FB33D 356-4599FD52BF3 356-D73ABC039C9 S3@2022 | S4@2024 | S5@2025 | S6@2025 | 356-9E7286DA2D8 | W02 | W02 | W02 | S9@2025 | S10@2023 | W02 | W02 | 356-5DE7EDB4695 356-F8E1F0B7102 S12@2025 | 356-89326653537 356-EA2D4885F6F 356-917195B3FB1 356-99E9A06472C 356-8DCE3EEFA1D 356-86BBF18EBBA S13@2022 | 356-7982AAA86DA 356-6A1FB687A38 356-3D9CD6EDF43 356-03B8A27E2F5 356-9CD0A19D4CA 356-3EF5FF53CAD S14@2024 | W02 | W02 | – | – | S15@2025 | W02 | W02 | 356-28863D27E0E 356-7E223554FCB S18@2025 | 356-0E92C27AC60 S22@2007 | W02 | 356-745CA18F662 356-7E223554FCB | 356-3898F646B70 356-84D214B8317 356-6F40D2B0398 356-BD3CD61539E S19@2020 |
| IR | Iran | – | 364-BF44A53E602 S2@2025 | 364-ABD37F1DF25 | S3@2014 | S4@2020 | S5@2025 | 364-AA6DA2A6184 | – | W02 | S7@2021 | S8@2021 | 364-4EF2E701E7C | S10@2023 | W02 | 364-9C20BD5D6F0 | 364-0CB1CBA8B3E 364-A5D1E076C08 S12@2024 | 364-61264846F43 364-D8A983EC922 S13@2022 | 364-99141D221E9 S14@2024 | – | 364-17D8231FD92 | – | – | 364-DCE4B28DDA3 S15@2025 | W02 | S17@2009 | 364-4EF2E701E7C | 364-B9423BE9BCC 364-C76096E053E | – | – | 364-0CB1CBA8B3E S19@2021 |
| MV | Maldives | W02 | 462-17F853A057A 462-7E6CD6646E5 S2@2025 | – | W02 | 462-9A5F7BECE84 S4@2023 | S5@2025 | 462-3528FC891C8 462-630987D6DC6 462-E6C3A9F8C89 S6@2025 | – | W02 | W02 | – | 462-A986BDB20CC 462-630987D6DC6 462-3BF9678E0CA S9@2025 | S10@2023 | W02 | W02 | 462-FBCD3B5C50A S12@2024 | 462-8E72523C804 462-929368D790D S13@2018 | 462-06119F4C60F 462-FEE9445557F S14@2024 | – | – | – | – | S15@2025 | W02 | W02 | 462-FA639A27009 S18@2025 | – | W02 | – | W02 |
| NP | Nepal | S1@2016 | 524-D957CB5807F S2@2025 | W02 | W02 | S4@2020 | S5@2025 | 524-AA56093C5E8 S6@2025 | 524-B7ED1CCC053 524-03DF11206F0 524-E1FBDB8BF69 524-F2448AA599D | W02 | – | – | S9@2023 | S10@2023 | W02 | S11@2011 | 524-4C41F0983B2 524-FAB0E4E967E 524-B69C188C0F7 S12@2024 | 524-1F550776B49 524-80780C94B94 524-843E3F79BC0 S13@2018 | 524-CDA4B8AE5CF 524-E094FAA3968 S14@2024 | 524-C4C3D1C372D 524-CBDB7470B61 524-3E5CEA8EED8 524-E5880A9E8F8 | – | 524-33E4D01483B | 524-5659BEA5A51 524-3B690136FB6 524-1A3A31C247A 524-6AAEC405512 | S15@2025 | W02 | 524-7A847F2D5F3 524-FADFE38D009 S17@2009 | 524-1742E7C5191 524-67211641543 524-6E9E1F5015A 524-8D1F7A1361B S18@2023 | W02 | S9@2023 | W02 | S19@2002 |
| PK | Pakistan | – | S2@2025 | W02 | W02 | 586-C0976596051 586-005B8417348 S4@2024 | W02 | S6@2025 | – | W02 | 586-E5274BFE9B1 586-2FB38543D6C S7@2021 | 586-A9F1C3DF752 S8@2019 | S9@2022 | 586-FB33B61906D S10@2023 | W02 | W02 | 586-172ECDE6522 586-4D5E27989C0 586-5EA1A70DA31 586-8CFEF354B3E S12@2024 | 586-88B3CA21615 586-EA7FC802B72 586-D936CBCCBF8 S13@2018 | 586-4B47F6BB206 586-4A0E12ACFD6 586-7ED55D331AF S14@2024 | – | – | W02 | W02 | S15@2025 | W02 | S17@2009 | 586-FBB3D84C647 586-483CE0EDC4D S18@2022 | 586-04FB1945F0F S22@2002 | S9@2022 | 586-1A7E634BC96 | 586-362D58EFEDA 586-7E199C419B0 CT-586-1BBAAE5B19 586-7F2D7CCC1D5 S19@2023 |
| LK | Sri Lanka | – | 144-CD69936049D 144-A3BD3643AED 144-458A1C8E7C1 144-FA36475CBC9 144-F28E1F8096F 144-2368DEFE63E S2@2025 | 144-307A6ECF961 S20@2019 S21@2024 | S3@2019 | S4@2022 | W02 | W02 | 144-E730C77B389 144-AEDAF9C457F | W02 | W02 | S8@2019 | S9@2025 | S10@2023 | W02 | W02 | 144-B238C5C6F15 S12@2024 | 144-993ED71AD64 144-B1B3596347F S13@2022 | 144-CE737A0493B 144-DD0BFA33EEC S14@2024 | – | – | 144-3C7FAEF5A91 144-2CE20AEF03C | – | 144-4762A20BED6 S15@2025 | W02 | 144-BCD04969A02 144-DCA14A1CAB3 S17@2009 | 144-66EB2FF9F91 144-6378EAFCEAA 144-3E35DBCAE5D S18@2025 | 144-4762A20BED6 144-5BBE9D2F089 144-8E2A15A9DA0 S22@2024 | W02 | 144-94C2907DE7C 144-3E35DBCAE5D | W02 |
| AM | Armenia | S1@2016 | 051-D57A4CFD36E S2@2025 | S20@2019 S21@2010 | S3@2023 | S4@2024 | 051-D1EAC3571F2 051-356D8020040 S5@2025 | S6@2024 | 051-A269DFBAABC | W02 | – | S8@2021 | S9@2024 | 051-D800720F771 S10@2023 | W02 | S11@2011 | 051-80CA5D443BF S12@2024 | 051-D9B3EF4AF67 051-61463941ED8 051-61E0C3D65D8 051-931A79F5A01 S13@2022 | 051-5E653C34D4E 051-61E0C3D65D8 051-0BBC250F9B0 S14@2024 | – | – | 051-504CBFE5C48 | – | S15@2025 | W02 | 051-C6571BD8747 051-9933E4712A4 051-08D8EDEC384 S17@2009 | 051-5EDF24E8B57 S18@2024 | 051-71CB2E922AF S22@2025 | S9@2024 | 051-A0602C012A0 051-D300519C987 051-5838B49A381 | 051-6A649DAAADE 051-771B6ADC4C5 S19@2024 |
| AZ | Azerbaijan | S1@2006 | 031-281CD88EAC6 031-AF616F69FE5 S2@2025 | – | 031-CE96A470E15 S3@2023 | S4@2024 | 031-67015D28228 031-FE1619813ED 031-9C3431082B3 031-80ED372E57E 031-F03CD2E47E5 S5@2025 | W02 | 031-A430A34161B 031-1206A02EC4D | W02 | 031-536DDF36361 | W02 | S9@2024 | S10@2023 | W02 | – | 031-4602BC234EA 031-C3980F728B5 031-D57857D670E 031-285E6662D36 031-DE676E3CECC 031-D4BF2149BEC 031-21251CFDBEE 031-F19AFB4A5D6 031-223439F0AF0 031-6F83AC767EF S12@2025 | 031-B9B691FC274 031-5D1ABA88BFC 031-42B8F22FF62 S13@2014 | W02 | – | – | – | 031-2A729431D6D | 031-BAF647D4822 S15@2025 | W02 | 031-0C4089C4126 S17@2009 | S18@2024 | 031-55AFBAF2956 031-F76D02F9E00 031-32776150E66 031-90933653017 031-93631E86652 S22@2025 | 031-7166CD723AD S9@2024 | – | W02 |
| BH | Bahrain | 048-2A43B263667 | S2@2025 | S21@2010 | S3@2022 | S4@2024 | 048-01544AC0CA4 S5@2025 | W02 | W02 | W02 | W02 | W02 | S9@2024 | S10@2023 | W02 | – | 048-E79AB88720E 048-D991D4CDDEB 048-D8849242F5E 048-B58D983C3A0 S12@2024 | 048-C62A8DE5D3F S13@2022 | 048-E2F081DD842 S14@2024 | 048-65189324EF8 048-4C30981A73B 048-93258A6B8C1 | – | 048-257C6BAA1E2 | – | W02 | S16@2025 | 048-01C2FD1F16C | S18@2024 | 048-5C48D79FA98 S22@2020 | S9@2024 | – | 048-58522C9E076 S19@2024 |
| CY | Cyprus | S1@2012 | 196-1AABBEDC5C0 196-9EA73CC9799 196-11E7E46043A 196-2211FF20392 S2@2025 | 196-BDAE31C77F8 196-67E68B9F63E S20@2016 S21@2023 | W02 | 196-2780C52C4D6 196-83544C31265 196-DFC74E966EF 196-ECCFDF146E2 S4@2024 | W02 | W02 | 196-8723AF586BD 196-52AFAAE9C43 | W02 | W02 | – | S9@2024 | W02 | W02 | 196-07FDAE6759F 196-5E6054E3A19 196-70D3F64E019 196-C3AA863891F | 196-807BDC58EB3 S12@2024 | 196-7FEB0FCB36E S13@2022 | S14@2024 | W02 | – | – | – | 196-FED27ED66BC 196-243BE9412D2 S15@2025 | W02 | 196-E9E65EB23B4 S17@2009 | S18@2024 | 196-31965DFF04F 196-B7E22532346 196-B6CE76BA474 196-2B0722079CD S22@2025 | S9@2024 | – | W02 |
| GE | Georgia | – | S2@2025 | 268-27AE197CE56 S20@2020 S21@2024 | 268-930AC507669 S3@2019 | W02 | W02 | W02 | – | W02 | S7@2021 | W02 | S9@2023 | 268-E463CF79A4A 268-832B5ED7C61 S10@2023 | W02 | S11@2011 | W02 | 268-077C55334C9 268-50E9E0FBE72 268-795FD0DB3A9 S13@2022 | 268-1E7D666F2F0 268-E463CF79A4A S14@2024 | – | – | W02 | W02 | 268-94CE5E9F822 S15@2025 | W02 | 268-4E42B14AE79 S17@2009 | 268-404B318D0A0 268-4E42B14AE79 S18@2023 | 268-78C37D6FAC2 268-A01F3E29E09 S22@2025 | S9@2023 | – | 268-C5ACDDBE25E S19@2024 |
| IQ | Iraq | – | 368-A8B88405844 S2@2025 | 368-497BFF0B682 | S3@2013 | S4@2022 | S5@2025 | 368-17B389EBBF0 S6@2024 | – | W02 | W02 | W02 | S9@2022 | S10@2023 | W02 | – | 368-C128D3E7226 368-136977DAC84 S12@2024 | 368-2FD9DA9931E S13@2022 | 368-145D89B6DCE 368-CEA5CA8CBD1 S14@2024 | 368-F89DE01E00E 368-377CBC59F07 | – | – | 368-60E735CA79E | W02 | W02 | S17@2009 | W02 | 368-436C3943D39 | S9@2022 | – | 368-9266CC88624 S19@2021 |
| IL | Israel | W02 | W02 | W02 | W02 | 376-C7C255714A1 S4@2024 | W02 | W02 | 376-8221A116DD1 | W02 | 376-ED12A356E35 S7@2021 | S8@2021 | S9@2024 | S10@2023 | W02 | 376-0934E0D3337 | W02 | 376-DF819614679 376-946BF228EA7 376-0BCB4D9D7BB S13@2022 | W02 | – | – | – | – | 376-CBECB52424C 376-250A3622837 S15@2025 | W02 | W02 | S18@2024 | 376-C67E5BD8262 S22@2023 | S9@2024 | – | 376-3AB301207A2 376-5A361A4BB18 376-4914FCD4099 |
| JO | Jordan | S1@2012 | S2@2025 | 400-24B357C9B84 400-5C167557DAC S21@2005 | 400-A928D135C26 400-00E073628FF S3@2023 | S4@2024 | S5@2025 | W02 | – | W02 | W02 | 400-377C5A0B515 400-663012E9C4D | S9@2024 | S10@2023 | W02 | 400-A9F4F9F5E96 400-5B62524B4E7 400-AEDA5E791D2 | 400-B5DC190C16E 400-4C1D2534E63 S12@2024 | 400-90A97820985 400-330C848E858 S13@2018 | 400-5596846D76B 400-B6C3BD7AA86 400-65DF132412A 400-6E34F6B827E 400-31C5E5145AC 400-0DCE08546B7 400-70448039B58 S14@2024 | – | – | 400-B863E1F9357 | 400-55E616EE9CF 400-57D40898CD9 400-DBC6FB7FB4F 400-9C784A5A0BF | W02 | W02 | S17@2009 | 400-C6BD99977BA S18@2024 | 400-E635F8EC7A1 400-D0DE55980EF 400-12C7B3DEF8F 400-8BBC51DED93 400-C833E13375D 400-9FAAFAE7995 400-A4A34A25CE8 S22@2006 | W02 | – | W02 |
| KW | Kuwait | – | 414-B6DDD222DC6 S2@2025 | 414-F18B41B2897 | S3@2020 | 414-B7EF03BE486 S4@2024 | S5@2025 | W02 | – | W02 | S7@2021 | – | S9@2025 | W02 | W02 | 414-428CC223316 | W02 | 414-B66CD3EBBD9 414-4CC7A4943A5 414-25F8063B57D S13@2022 | W02 | – | – | – | – | S15@2025 | W02 | S17@2009 | W02 | 414-96753603EAB 414-8532C75C29A | 414-89B5CC7C484 S9@2025 | – | W02 |
| LB | Lebanon | – | 422-E7C2551847B S2@2025 | – | S3@2020 | W02 | 422-A2C0DAF30C1 S5@2025 | 422-BADEFF9C3B7 S6@2019 | – | W02 | S7@2021 | S8@2002 | S9@2019 | S10@2023 | W02 | W02 | 422-65E30D4ED7D 422-95013D11714 S12@2024 | 422-53BC1CE32F3 S13@2018 | 422-7BDF3637083 422-A9837138C16 422-FBBABD5D33D 422-3031664D14B 422-4C89FF4776A 422-91EB42E5412 422-C018D8EF2F3 S14@2024 | W02 | – | – | W02 | W02 | S16@2025 | S17@2009 | S18@2019 | W02 | 422-C804C9A87FA 422-2B8C79590B5 S9@2019 | – | W02 |
| OM | Oman | – | S2@2025 | – | 512-4346AFFC3EB S3@2023 | S4@2020 | S5@2025 | W02 | – | W02 | W02 | – | – | 512-8F3CD1E3C21 512-A8FE22B7A10 S10@2023 | W02 | 512-C1ADA7ACD9E | 512-5760416ED39 S12@2024 | 512-55ABAFDB924 512-F46D7A45210 512-D9B1CE71A4A S13@2022 | 512-1AB7474A0E9 S14@2024 | W02 | – | – | – | S15@2025 | W02 | W02 | – | 512-34CEB3F9F1E | – | – | W02 |
| QA | Qatar | – | 634-7D6697B86E5 S2@2025 | W02 | S3@2022 | S4@2018 | W02 | W02 | – | W02 | W02 | – | S9@2025 | S10@2023 | W02 | – | 634-6E882C67D5F S12@2024 | 634-0218131A37A 634-2B91D1F592D 634-1EB506F4758 S13@2022 | S14@2024 | 634-C85CAFDB0FB 634-005DCF66467 | – | – | W02 | W02 | S16@2025 | 634-214A30F56CE 634-49313ED196A 634-8693C1B13F6 | S18@2025 | W02 | W02 | – | W02 |
| SA | Saudi Arabia | – | 682-79F4ED3C9FC S2@2025 | 729-FEF29D190BA | S3@2019 | W02 | W02 | W02 | – | W02 | W02 | 682-D11619E2665 S8@2018 | S9@2025 | W02 | W02 | 682-50F815B5D1D 682-F351E1E9DF3 682-02F24105A20 682-DE9FE6C51D5 | 682-0204D1B4022 682-339E14AB1A9 682-A3470103C08 682-A42B15F05FD S12@2024 | W02 | S14@2024 | W02 | – | 682-2A8961EABE5 | – | W02 | W02 | W02 | S18@2025 | 682-3DA3D6C217E 682-149A3BD3C78 682-B505CED9D17 S22@2022 | W02 | – | 682-A2FE186C8D9 682-A7B5DE55DAC 682-1AA2E6C065B S19@2024 |
| PS | Palestine | – | W02 | S21@2013 | S3@2022 | S4@2024 | W02 | 275-24277993060 S6@2023 | – | W02 | W02 | – | S9@2023 | S10@2023 | W02 | 275-1639661F8DB | W02 | 275-3C71A733746 | 275-A25CA2FF388 275-48394C3B4E8 S14@2024 | – | – | 275-BC9B053622F | 275-8848A1E83FD 275-BC9B053622F | S15@2025 | W02 | 275-9D5C28F7599 | S18@2023 | 275-FCA0D7501C1 S22@2020 | S9@2023 | W02 | 275-82604094C5C 275-99B37E6A7D9 275-36F9EA15A5B S19@2013 |
| SY | Syria | 760-076B20C30D1 | S2@2025 | – | S3@2010 | – | 760-9F3A2E75BDA S5@2025 | – | – | W02 | S7@2021 | W02 | – | S10@2023 | W02 | 760-B716933047E S11@2011 | S12@2018 | 760-5FA4E9CDBC3 S13@2022 | CT-760-F3F5B6D27A 760-B5969DF2B42 760-A7A26822AD6 S14@2024 | – | – | – | – | S15@2025 | S16@2025 | S17@2009 | – | 760-E0B645FB733 760-40BB286743B 760-A974CA9EAFB | – | 760-4607CCA23A0 | 760-A3153935817 S19@2022 |
| TR | Türkiye | 792-E60FA80AB5F S1@2014 | 792-E60FA80AB5F S2@2025 | S20@2019 S21@2024 | S3@2023 | S4@2024 | S5@2025 | W02 | 792-5ACE2A4F93E | W02 | W02 | 792-BDE0BCFD37E 792-4E8D4B23A44 792-CAC80A79002 792-04041E23F54 S8@2021 | S9@2024 | S10@2023 | W02 | W02 | 792-206628E1298 S12@2025 | 792-B533ADC2B86 792-193E3E8E0C8 792-AF4176C58B2 792-AA410AC44BC 792-4CD8A86642D S13@2022 | 792-7E5BFE1AC82 792-1748CDC7328 792-FDF04311A05 792-B15799D53B9 S14@2024 | W02 | – | W02 | – | W02 | W02 | 792-E6EB512AFB5 792-CC03559B8E4 792-FD671B0406B 792-B15799D53B9 792-7E5BFE1AC82 S17@2009 | 792-EF6ED626A12 S18@2024 | 792-EFF71E64408 792-EA540A60BAA 792-E5E8AF02BCD 792-8A00FA9B2F4 792-0CDD5FE887B S22@2025 | W02 | 792-4076AB7873C | W02 |
| AE | United Arab Emirates | – | S2@2025 | – | S3@2022 | S4@2020 | W02 | S6@2024 | – | W02 | S7@2021 | S8@2021 | – | W02 | W02 | 784-E07A71A77CA | W02 | 784-BBE466229EF 784-111E8BFFA8D 784-6554461E0D8 S13@2022 | 784-E4665C5C4D2 784-6EF036F90B7 784-D7ECA64F1BD S14@2024 | – | – | – | – | W02 | W02 | – | – | 784-0C6962640D5 784-564678547C8 784-E3713686335 784-6117D54D2BA | W02 | – | 784-1E46A58634B S19@2021 |
| YE | Yemen | – | S2@2025 | – | S3@2013 | W02 | W02 | 887-AC28E5629EC 887-8229F4C4CC5 | – | W02 | S7@2021 | – | S9@2013 | S10@2023 | W02 | W02 | S12@2019 | 887-65BE8610766 887-225E9C9DEBE 887-E7EA4F7CE18 S13@2022 | 887-4E728F35582 887-88231D6E165 S14@2024 | – | – | – | 887-212D3300688 | 887-E05AF219CBA 887-4510C3B5825 S15@2025 | W02 | 887-C4A4F95E218 887-18159B8CDB7 S17@2009 | S18@2013 | 887-6E0FA2F12F0 | S9@2013 | – | 887-30FFEA01248 |
| BY | Belarus | 112-FFEF7495166 | 112-907C4F6DC6D 112-9BB4F647FE9 S2@2025 | W02 | S3@2019 | S4@2022 | S5@2025 | 112-10942106173 112-D8D9546D8AE S6@2025 | – | W02 | W02 | S8@2021 | S9@2018 | S10@2023 | W02 | 112-A41DFBC1EA3 | 112-596B605E3CD 112-F4C7A5B05C5 S12@2024 | 112-63FFCFEEC65 S13@2022 | 112-FCC32201774 S14@2024 | – | – | – | – | S15@2025 | S16@2025 | 112-8F973079771 112-E42EA460343 S17@2009 | S18@2018 | S22@2025 | S9@2018 | – | 112-22E06739DAB 112-65C5297B3A4 112-B26947E6381 S19@2024 |
| BG | Bulgaria | S1@2012 | 100-22665889EDF 100-440C94E8FE8 S2@2025 | W02 | S3@2023 | S4@2024 | W02 | S6@2025 | W02 | W02 | 100-251122D5EA2 S7@2021 | S8@2021 | S9@2023 | 100-0173E7BED96 100-6CD52BD65C0 S10@2023 | W02 | S11@2011 | S12@2024 | S13@2022 | S14@2024 | – | – | – | – | W02 | S16@2025 | 100-3728770CCCD 100-C548F175E22 100-F961FE2B51D S17@2009 | 100-7217F676EA6 S18@2023 | 100-EA6EFC87A0B 100-D3E95E99FAB 100-7E997ECB977 100-0A8C967A509 100-DE1377EFAEC S22@2024 | S9@2023 | 100-1C2424D6FF4 | 100-9948265FBD5 100-17CA1847CB0 100-35FBC0CE8CA 100-77489D284A9 S19@2023 |
| CZ | Czechia | S1@2012 | 203-466745B8B67 203-E9C6D52AF33 203-A8E0A696561 S2@2025 | W02 | 203-82CC5AF6DBF 203-D78C830355E 203-8BF5EF16769 S3@2023 | S4@2024 | 203-B2ABEA08E25 203-4A02EF55833 203-ED05466D63F 203-060D94AB0A6 S5@2025 | 203-D8DFAE966B6 S6@2025 | W02 | W02 | W02 | S8@2021 | S9@2025 | S10@2023 | W02 | S11@2011 | 203-F5A0454858E 203-ED394E8D5DC S12@2024 | 203-28382A3CBDF 203-2BD3C209EB2 S13@2022 | S14@2024 | – | – | – | – | 203-060D94AB0A6 S15@2025 | 203-72F27A63125 S16@2025 | 203-26B162E3ACA 203-EAF94CE2079 S17@2009 | S18@2025 | 203-D11AF1B2E47 S22@2025 | S9@2025 | – | 203-5496222FB7F 203-ED394E8D5DC 203-8B1F509EB6C 203-E16846E5CD5 203-ECF97638471 203-1816231C4F8 203-01DF366F2C5 S19@2023 |
| HU | Hungary | S1@2012 | 348-D3F6A86D5ED S2@2025 | W02 | S3@2023 | 348-5EC16746869 S4@2024 | W02 | S6@2025 | – | W02 | W02 | S8@2021 | S9@2023 | S10@2023 | W02 | – | 348-9AFC60D9D11 S12@2024 | 348-9C8756F9827 S13@2022 | 348-B744C15AE9C S14@2024 | 348-BED911DE173 | – | – | – | 348-E182CE90A56 348-CD6BB241BCC CT-348-60B7AB3CD5 S15@2025 | S16@2025 | S17@2009 | S18@2023 | 348-C6E9ECFED9F 348-760928EAC80 348-28F9B2E0653 S22@2025 | S9@2023 | – | 348-9AFC60D9D11 348-5AD9D1FBA73 348-4DAB48B5123 348-7211AC7D2A0 348-5C960C9948C 348-CEA917E3216 S19@2023 |
| PL | Poland | S1@2012 | W02 | W02 | 616-FA23EA943BF S3@2023 | S4@2024 | 616-450C181BD11 S5@2025 | S6@2025 | W02 | W02 | W02 | 616-0BEB325813F S8@2021 | S9@2025 | S10@2023 | W02 | S11@2011 | 616-E964CC01683 S12@2024 | 616-289C65EC205 616-C5636387BE4 S13@2022 | 616-A225ACBB72F 616-7B2475B96C5 S14@2024 | – | W02 | 616-17813D9FB30 616-63A98EAFD2D | – | W02 | 616-D9D72418BD2 S16@2025 | S17@2009 | S18@2025 | 616-753D5D4774E 616-A43C41E1B00 616-D7349CA3EAC S22@2023 | S9@2025 | 616-AFB4BCE2882 | 616-DC886118E22 616-5BD209192ED 616-9E58E929210 616-00E54DCB8D1 S19@2023 |
| MD | Moldova | S1@2005 | S2@2025 | S20@2020 S21@2024 | 498-8F438A44F5B 498-F11C40E5410 S3@2023 | S4@2024 | 498-EC6A05510C7 498-DB8D2A232B6 S5@2025 | S6@2025 | 498-83F0625ED85 | W02 | W02 | 498-94BF48EB205 S8@2021 | 498-0462212FE33 S9@2024 | S10@2023 | W02 | 498-AC72C2FD0A4 498-0462212FE33 498-A72D31B3829 498-D03AC8834BB | W02 | 498-12FF8167776 498-F332707088D S13@2022 | W02 | – | – | – | 498-F20C053B9FD 498-5E95A0B20F1 498-CFEBA9E4BD8 | W02 | W02 | 498-1D48BDC5372 498-D03AC8834BB 498-18153166E7A S17@2009 | 498-1D48BDC5372 S18@2024 | 498-637FF7A872C 498-45986ABF93A 498-C60BFBA9E8E S22@2025 | S9@2024 | 498-13516E7E437 498-0A10524525E 498-EDF40A2E742 | 498-A4C2B7C1139 498-89571A235C2 S19@2024 |
| RO | Romania | W02 | W02 | W02 | 642-35CF8F1BC1D S3@2023 | S4@2024 | 642-35CF8F1BC1D S5@2025 | 642-0FE63BC063C 642-FEEE62342D8 S6@2025 | – | W02 | S7@2021 | S8@2021 | S9@2023 | S10@2023 | W02 | 642-605D9989962 S11@2011 | 642-1D04469A732 S12@2024 | 642-61A237AB9DE S13@2022 | 642-BE01E39FBF2 S14@2024 | 642-9E0250722AC | – | – | 642-C977D890CCD | S15@2025 | W02 | 642-EE5DA57A00A 642-8B97A9055D5 S17@2009 | 642-EE5DA57A00A S18@2023 | 642-F9B7085446C 642-3D07201A2FF 642-BFF588B1B28 S22@2025 | S9@2023 | 642-95700F98912 | W02 |
| RU | Russia | – | S2@2025 | W02 | S3@2021 | S4@2024 | S5@2025 | S6@2023 | – | W02 | S7@2021 | S8@2021 | S9@2019 | S10@2023 | W02 | W02 | S12@2024 | 643-219F7C6B9AC 643-57DA058BA8E S13@2022 | 643-C208CF23DD9 643-60ED5059278 S14@2024 | – | – | 643-9A996A0A1C5 | – | 643-836087DE83D S15@2025 | 643-E032B7881B6 S16@2025 | W02 | S18@2019 | 643-F8C35148E68 643-F51EF02B015 643-947F724BCE7 S22@2025 | S9@2019 | 643-3C6364C7E3A | S19@2024 |
| SK | Slovakia | S1@2012 | 703-A3E892CCC0B S2@2025 | W02 | S3@2023 | 703-6DADC07593D S4@2024 | W02 | 703-1F9D191B101 S6@2025 | – | W02 | W02 | S8@2021 | 703-F202EC45DC7 S9@2023 | S10@2023 | W02 | – | S12@2024 | 703-0176F078FF7 S13@2022 | 703-12E55DD58E4 S14@2024 | – | – | – | – | 703-00EC517C41C CT-703-C655BE5ADE S15@2025 | W02 | S17@2009 | S18@2023 | 703-0021714F762 703-77A9A9C5FF9 703-779B09AC36D 703-642648B7AD9 S22@2025 | S9@2023 | – | 703-19847CEC575 703-4C53A5D45D1 703-26C6B758C2F 703-9F3D9AA96F3 S19@2023 |
| UA | Ukraine | S1@2007 | W02 | 804-81C6A45DE02 804-F655CF49BCF S20@2020 S21@2021 | S3@2021 | S4@2017 | W02 | 804-42CCA5B2ACD S6@2025 | – | W02 | S7@2021 | 804-2D916A35336 S8@2020 | 804-FA021339118 804-3198B10E178 S9@2019 | 804-2F8B3BA3AD0 S10@2023 | W02 | 804-732DC9F983F | W02 | 804-1E95B909617 804-85E191FBA12 804-D744192F338 804-2FC5E9A72F8 804-EE05780B5C3 S13@2022 | W02 | 804-BC8516C345A | – | 804-CDD4FEB12D7 804-08C982944C1 | W02 | 804-2D0DBEE6E71 S15@2025 | W02 | W02 | S18@2019 | 804-B107F70A92B 804-1AC13359808 S22@2021 | 804-1651CD0E951 S9@2019 | – | 804-4AFE65D53DD 804-CBD79ADF9C4 804-0685A1C4BC4 804-A21823ADE0A 804-5BAF3ACA1F4 804-31651EAE2F8 804-754B7C098ED 804-44CA22D0588 S19@2022 |
| AX | Åland Islands | – | – | – | – | – | – | – | – | 248-8BF7AE0D983 | W02 | – | – | – | – | – | – | CT-248-3388BA12E9 | – | – | – | – | – | – | W02 | – | – | – | – | – | – |
| DK | Denmark | S1@2012 | 208-844726B425E 208-A668F8A32ED S2@2025 | W02 | S3@2023 | S4@2024 | W02 | S6@2025 | – | W02 | W02 | S8@2009 | S9@2025 | S10@2023 | W02 | – | S12@2024 | 208-01F625F859E 208-A828D5320A4 208-9726AA00B33 208-7DDF8CA2B2B S13@2022 | S14@2024 | – | – | – | – | 208-E77D9EDCCE5 208-F1F3697CB7B CT-208-7560FFFA56 S15@2025 | W02 | 208-DEABB91D2E9 S17@2009 | S18@2025 | 208-870569A9F1A 208-AB186B0A48B 208-B7371861A4B S22@2025 | S9@2025 | – | 208-EE94C1EBEE4 208-FA4C9EA9A97 208-7BE3B918C88 208-FFAB97F5C13 208-5E6993503CD S19@2023 |
| EE | Estonia | S1@2012 | 233-17F1D9EA4CC S2@2025 | W02 | S3@2023 | S4@2024 | W02 | 233-18D4E9C4136 S6@2025 | – | W02 | S7@2021 | S8@2017 | S9@2023 | S10@2023 | W02 | – | S12@2024 | 233-0B24C6AE53E S13@2022 | 233-1B072AEE13D S14@2024 | – | – | – | – | 233-64319480922 233-25896BB8FC7 S15@2025 | W02 | S17@2009 | 233-657CA2A822E S18@2023 | 233-395D67482EB 233-E0E7CB2E52A 233-A55AB276625 233-8D91C569BA0 S22@2025 | S9@2023 | – | W02 |
| FO | Faroe Islands | – | – | 234-6888AF7094D | – | – | 234-CC13208CE8A | – | – | 234-3B4431AF304 | S7@2021 | – | – | – | – | – | S12@2017 | 234-E3BDCE06725 | S14@2024 | – | – | – | – | – | W02 | – | – | – | – | – | S19@2003 |
| FI | Finland | S1@2012 | 246-73AE387304A S2@2025 | 246-12E7996425D 246-B781F063591 246-6588971A9FD S20@2018 S21@2024 | 246-C8D1ECE654C S3@2023 | S4@2024 | 246-0572DC0C083 S5@2025 | S6@2025 | – | W02 | W02 | S8@2021 | S9@2025 | S10@2023 | W02 | 246-4DE5501C37B S11@2011 | S12@2024 | 246-CB94EEEB365 246-6D1A1D2DDEE S13@2022 | S14@2024 | 246-268FFD77A1A | – | – | – | 246-71FBA7C83EB 246-9B3377BBBE6 S15@2025 | S16@2025 | 246-F6AC5A47EBE 246-2C04CB8F3A2 S17@2009 | S18@2025 | 246-EE225F7E257 S22@2024 | S9@2025 | – | 246-697A73AFBAF 246-D87CCE8D613 246-6DB592ECB03 246-B74B8E8F264 246-6E681AEF900 S19@2023 |
| GG | Guernsey | – | – | – | – | – | W02 | – | – | 831-6B055CEBF63 | W02 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| IS | Iceland | – | S2@2025 | 352-9B5A398079C S20@2019 S21@2004 | S3@2023 | S4@2024 | S5@2025 | S6@2025 | 352-3BD17BD3281 | W02 | S7@2021 | – | 352-6818710BD4B S9@2024 | S10@2023 | W02 | 352-F8ECE4AE21A | S12@2024 | 352-AAF88394980 352-75290E54193 352-32F2FCCE048 352-0ABA2A4B3E2 S13@2022 | S14@2024 | – | – | – | – | W02 | W02 | – | 352-AD7F958307E S18@2024 | 352-FB9327DB411 S22@2025 | S9@2024 | – | 352-3567E5E6A27 S19@2023 |
| IE | Ireland | W02 | W02 | W02 | S3@2023 | W02 | S5@2025 | S6@2024 | – | W02 | W02 | S8@2021 | S9@2024 | S10@2023 | W02 | 372-BC6DB1E018A | S12@2024 | 372-752D0B0D4C5 372-F5068CC9173 372-C6EBE77AF92 S13@2022 | W02 | – | – | W02 | – | S15@2025 | W02 | S17@2009 | S18@2024 | 372-EB092D6EE4E 372-DC1D9564A7D 372-7BCA5812A3F 372-217CF97629F S22@2025 | W02 | – | W02 |
| IM | Isle of Man | – | W02 | W02 | S3@2015 | W02 | – | W02 | – | 833-9A7D83245C8 833-A0E602C0E85 | W02 | – | 833-370F869B56D | 833-03E59DCD31A | 833-7E39AE7A953 | – | – | 833-80DE8776CA3 | S14@2024 | 833-85BDC8DDC44 833-2C9652AD484 | 833-931506C7673 | – | – | 833-708A73AC4E5 833-4E9B691D127 833-58BEF2E8F11 | S16@2025 | – | – | 833-CBBCA7D5F5D 833-07A84ABFF70 833-F7A58AB90D5 S22@2008 | – | – | – |
| JE | Jersey | – | – | – | 832-EFA11DDC67D 832-AC25B1BC0C6 | – | – | W02 | – | 832-DC5FD8A89B2 | – | – | 832-20291196A90 | W02 | W02 | W02 | – | – | W02 | – | 832-6C43C67DF56 | – | – | W02 | W02 | 832-18155EDE12B | – | – | W02 | – | 832-5A604ACA347 |
| LV | Latvia | S1@2012 | W02 | W02 | 428-D51A87F296E 428-4C24B2FF832 428-4416A921EAA S3@2023 | S4@2024 | 428-D51A87F296E 428-4EE11FE7740 428-687E70FB934 428-03C9A7F840C 428-8011ACE8622 S5@2025 | 428-CACEF9F8703 428-ED35B802206 S6@2025 | 428-466714E71B3 | W02 | 428-5F4561B7D85 S7@2021 | 428-01EA88FB394 S8@2021 | S9@2024 | S10@2023 | W02 | 428-9340AD3695F 428-424191E47BD 428-A03906F6429 428-1022E3C1497 | 428-6CF7DA5BA54 428-B111B668332 S12@2024 | 428-4B7D372D945 S13@2022 | S14@2024 | – | – | 428-C6AB7AFF1D5 | 428-04176AAB626 | S15@2025 | 428-8A42C5AC888 S16@2025 | 428-41C1E9A8E75 428-6BEA47FB939 S17@2009 | S18@2024 | 428-D361F9CE672 428-92653EB12A7 428-69EBF75A39A S22@2023 | S9@2024 | – | 428-4C345B36C09 428-12CDD482EEA 428-94D3C34B963 428-8D375C3B92D S19@2023 |
| LT | Lithuania | S1@2012 | 440-8F11D3EC223 440-D359AB853CE S2@2025 | W02 | S3@2023 | 440-DF6D58E8A1A S4@2024 | 440-36CE1370EDB 440-5DB437B90A3 440-42A48FE6942 S5@2025 | S6@2025 | 440-F0A59252E13 440-981A8A86474 | W02 | S7@2021 | S8@2021 | S9@2025 | S10@2023 | W02 | – | S12@2024 | 440-03EE1F708B8 440-230E1AE6D59 S13@2022 | 440-11E3514209D S14@2024 | – | – | – | – | 440-4F8107274D8 S15@2025 | W02 | 440-2EEA3A97564 440-C33EB278486 S17@2009 | 440-C33EB278486 S18@2025 | 440-0143223F0AA 440-6CE27FD2EBA 440-2B86DFDC264 S22@2025 | S9@2025 | – | 440-6A5CC7A90A0 440-8E57A1D97ED 440-1596E2D33A0 S19@2023 |
| NO | Norway | – | 578-00C643C1FE3 S2@2025 | 578-39F8FF56B66 S20@2017 S21@2024 | S3@2023 | S4@2024 | S5@2025 | S6@2025 | – | W02 | S7@2021 | S8@2021 | S9@2025 | 578-6979EBAEE76 S10@2023 | W02 | S11@2011 | S12@2024 | 578-B69BC5E582C 578-38AB76878B5 578-57F5875D7C0 578-F9C5E9351FA S13@2022 | W02 | – | – | – | – | 578-F09D0FBA754 578-32A1A4A152D S15@2025 | W02 | 578-4C80BB0B13C S17@2009 | S18@2025 | 578-9BC5C86548C S22@2025 | S9@2025 | – | 578-7F6318C7C80 578-898A8EE50C2 578-5F1B7605AD7 S19@2023 |
| SJ | Svalbard and Jan Mayen Islands | – | – | – | – | – | – | – | – | 744-E8D2CB47CB3 | W02 | – | – | – | – | – | – | – | 744-EACD5CE4F95 | – | – | – | – | – | W02 | – | – | – | – | – | – |
| SE | Sweden | 752-D9E8647288E S1@2012 | 752-9701FAC41C8 752-2830470A355 S2@2025 | W02 | S3@2023 | S4@2024 | 752-60A5802F633 752-7EB417420E0 S5@2025 | S6@2025 | 752-4617DAC202D | W02 | W02 | S8@2021 | S9@2024 | S10@2023 | W02 | 752-E0D3E356178 752-123795A7414 752-7BB889DCC82 S11@2011 | 752-4CFC9D45D0E S12@2025 | 752-7D43BA403C2 752-A4A9419FA63 752-D096CB386B9 S13@2022 | S14@2024 | – | – | 752-A45180FDC95 | – | 752-038D87E7C08 752-7A5DE137B91 S15@2025 | W02 | S17@2009 | S18@2024 | 752-855235513EC 752-AC7A3E7086B S22@2025 | S9@2024 | – | 752-2C1B3F73FDC 752-7119CB99D29 752-48387F6C6E4 752-BDE88057091 752-8E728458320 752-3D3235EEDCF 752-2F010FF85D1 752-AE3115422B7 752-5F503A3ACBF 752-0DD642B3F2A S19@2023 |
| GB | United Kingdom | W02 | S2@2025 | 826-635493231A5 S20@2019 S21@2024 | W02 | S4@2024 | W02 | 826-17E4B30EB2B 826-66A64EBD4EC 826-85236693959 S6@2025 | – | W02 | W02 | W02 | S9@2024 | 826-DAAF359247D S10@2023 | W02 | 826-64E96763BE4 826-93649F7FC40 | S12@2024 | 826-DA11A446947 826-71883D6BFAF S13@2022 | 826-4F8DF817589 S14@2024 | – | – | 826-93EB9F47940 826-7FC55BDE5EA | – | 826-55D4E4DCAAC S15@2025 | W02 | S17@2009 | S18@2024 | 826-B22130C3FFB 826-D01D923F29E 826-6AA21BBA885 S22@2006 | 826-6EA3F78101C S9@2024 | – | 826-0BA2C3ED1E8 826-91EA86F776F 826-2C6384407F9 826-FE307974337 S19@2017 |
| AL | Albania | – | 008-D4DCE69AF1D S2@2025 | W02 | 008-E03CF663719 008-7A78D4B3AD6 008-7292457FD7C 008-67C096FDF0D S3@2023 | 008-DD0E0ED91A0 008-7176042CEDF S4@2024 | 008-BE059C9260A 008-82503657821 S5@2025 | W02 | – | W02 | S7@2021 | 008-F042C59E3C6 008-28C9E66675E S8@2009 | 008-83B2339A85F S9@2025 | 008-6B273093F78 S10@2023 | W02 | 008-0E1DA414E5D 008-D8B9EB1A2F8 008-A68F025EE5F | W02 | 008-2903F41C86C 008-E0A10210B3A 008-287119926B9 008-93C041F5CD6 008-727E3D7B1DA S13@2022 | 008-80B87EA0886 008-4F0A10CCB9A S14@2024 | 008-87C7C0F2ABB | – | – | 008-ED5D6CC5B01 | 008-07027EEBD63 S15@2025 | W02 | 008-24BDF5A6B75 008-5C979A6C2F6 S17@2009 | S18@2025 | 008-CA180F7194F 008-353851160C5 S22@2023 | 008-BFAE9D6EE63 S9@2025 | – | 008-40467071D7E 008-A62864A51A7 S19@2022 |
| AD | Andorra | – | S2@2025 | – | 020-A9EF483A76C S3@2020 | – | S5@2025 | – | – | W02 | W02 | – | – | S10@2023 | W02 | – | W02 | 020-5D48E58BFB6 | S14@2024 | – | – | – | – | S15@2025 | W02 | – | – | 020-5C8CD00B71B | – | – | 020-3983C2805C7 |
| BA | Bosnia and Herzegovina | – | 070-AC86F11C92D S2@2025 | S20@2012 | S3@2023 | S4@2024 | 070-3F6E0112867 S5@2025 | 070-2B1817412CB S6@2024 | – | W02 | – | W02 | S9@2023 | 070-5CC16CD2E12 070-7036D08CD14 070-E96318BA561 S10@2023 | W02 | – | 070-9833B0000A8 070-3614296865E S12@2024 | 070-B614104880E 070-4D40DF0325A S13@2022 | S14@2024 | – | – | – | – | S15@2025 | S16@2025 | 070-61DAF55FCBD S17@2009 | S18@2023 | 070-30E6F06D7DE 070-2B2F672E461 | S9@2023 | – | 070-956AE20E5F0 070-732B1EB9552 S19@2024 |
| HR | Croatia | S1@2012 | 191-F7FC20B35C8 191-35532655F6A S2@2025 | W02 | S3@2023 | S4@2024 | S5@2025 | 191-B9B346C503B S6@2025 | W02 | W02 | S7@2021 | 191-B4A7D553112 191-0C2188042C7 191-8C481477DB2 191-5336727EF69 S8@2021 | S9@2023 | S10@2023 | W02 | 191-D06B9D40592 | S12@2024 | 191-2765FAE45C3 191-77B3E7638A8 S13@2022 | 191-77B3E7638A8 S14@2024 | 191-3AC0F8CE26C 191-D42A254750B | – | – | – | 191-CCBF7A1FF5B S15@2025 | W02 | 191-0AFB105AF16 191-0BF54085767 S17@2009 | S18@2023 | 191-C437F7C3879 S22@2016 | S9@2023 | – | 191-583FB1A230D 191-519712BE86B 191-FB33EF1AB87 S19@2023 |
| GI | Gibraltar | – | 292-39F39C6025B 292-E37A0AE0025 | – | S3@2010 | 292-5615F9FEFC0 292-11044FEB75F | W02 | – | – | W02 | W02 | – | – | W02 | 292-6B50823DA44 292-D273B326E67 292-0B9CD905DD8 | – | S12@2016 | – | S14@2024 | – | – | – | – | 292-FA3441A1B40 292-6E5F9DF760F 292-52413137E85 292-16AB0A7CD59 292-C05E7CB1EE5 292-489D02A2008 | 292-E092547CE7C 292-6F426F894B1 292-85218F4C969 S16@2025 | 292-45A314B3D6A | – | – | – | – | – |
| GR | Greece | S1@2012 | W02 | W02 | S3@2023 | S4@2024 | S5@2025 | S6@2025 | – | W02 | W02 | S8@2021 | S9@2023 | S10@2023 | W02 | W02 | 300-89F73958005 300-552B4594B0E S12@2024 | 300-8FF8C6AB9C3 300-07B004121CA S13@2022 | 300-E1CDA477907 S14@2024 | 300-0C50A1CC0A6 | – | – | – | 300-4210EF3143C 300-690959D7AD5 300-A00F5FF616A S15@2025 | S16@2025 | S17@2009 | S18@2023 | 300-E0C75C8CCE5 300-6FBC1CD3C90 300-E96FA3A8D55 300-202E73219FF S22@2016 | S9@2023 | – | 300-6CFC41BCF46 300-79D669D1978 300-3D6DA2BD54D 300-BC86A6DFC9F 300-65D86F8093E S19@2023 |
| VA | Holy See | – | – | – | 336-19EC679A47E | – | 336-5AF80C605A5 | – | – | 336-8868DF5E272 | W02 | – | – | – | – | – | – | 336-EC34456870D | – | – | – | – | – | – | W02 | – | – | – | – | – | – |
| IT | Italy | S1@2012 | S2@2025 | 380-2811D1F2853 380-43EDE983785 S20@2019 S21@2009 | S3@2023 | 380-643C8457E2D S4@2024 | 380-A8809F09D7E 380-655B628A569 S5@2025 | S6@2025 | 380-BDBFD166D29 | W02 | S7@2021 | S8@2021 | W02 | S10@2023 | W02 | 380-8630345FF05 380-F1C70F4FE8D 380-662EFED0F8C 380-41343A35E1A S11@2011 | 380-D546F1290C7 S12@2024 | 380-05C75A93824 380-0EEE09AFB08 S13@2022 | W02 | – | – | – | – | S15@2025 | W02 | S17@2009 | S18@2024 | 380-982137C46BA 380-EBB9E3EA5E6 380-D52D3DAEFCB 380-DFED20EA13E S22@2011 | S9@2024 | – | 380-6E36B169518 380-3E660519121 380-C840EADD273 380-7E517A33D22 380-3D278476780 S19@2023 |
| MT | Malta | S1@2012 | 470-50ABCBF43C7 470-4260F45ADB9 470-1D367120094 S2@2025 | 470-0B6EA90FCA3 470-3C97F5D4E3D S20@2012 S21@2012 | W02 | S4@2024 | W02 | S6@2025 | W02 | W02 | S7@2021 | – | S9@2024 | S10@2023 | W02 | 470-2247269F98C 470-4B67DA48299 470-B6156D57D3A | 470-823A665AEB5 470-837D6B6E327 S12@2024 | S13@2022 | 470-4FFFD0DB94C S14@2024 | – | 470-3C1124A2374 | 470-5166F0CDFDE | – | 470-5DF74E6E1C6 S15@2025 | W02 | 470-12B896C3617 | S18@2024 | 470-E58138ADC50 S22@2024 | S9@2024 | – | 470-64CE14BCA45 470-0D78FB467EF 470-EDE941C0D01 470-A21E9918CF7 470-678AB394402 S19@2023 |
| ME | Montenegro | W02 | S2@2025 | 499-61064E0AD04 499-905A36E9F9B S20@2008 | S3@2023 | S4@2024 | 499-85460DDE95E 499-DCE071A093B S5@2025 | S6@2025 | W02 | W02 | 499-F47657333F4 S7@2021 | S8@2019 | S9@2023 | S10@2023 | W02 | 499-3EE056A3278 | 499-EEB76B9EBC3 499-5E2ACF75F2E S12@2024 | 499-524128BD9DA 499-63A4250651B S13@2022 | 499-B330AADE3DF S14@2024 | – | – | – | 499-16146B1B336 499-A6B85AB058E 499-5E37FDFB0CC | 499-54DD28564F1 499-28E85BD6A36 S15@2025 | S16@2025 | 499-6E9F53198E2 499-8F7F664CE0C 499-3EE056A3278 S17@2009 | 499-52A8CB7BC10 S18@2023 | W02 | S9@2023 | – | 499-F0C6EC36C0D 499-B78F057E817 499-03E2045A8B9 499-946D2F9B498 499-718BA93ADC0 S19@2019 |
| MK | North Macedonia | – | W02 | S20@2013 | S3@2023 | S4@2024 | 807-46A0B1499D7 807-672341DFA5E S5@2025 | W02 | – | W02 | W02 | S8@2021 | S9@2023 | S10@2023 | W02 | 807-092E29F0530 S11@2011 | W02 | 807-1C0EAE24037 807-D684221BF2C 807-902ACB59179 807-9CF631A9442 S13@2022 | 807-A8BA4792EF5 807-ED6673EFC44 807-D0452D358EB S14@2024 | – | – | W02 | – | 807-CC2B08B1E9E 807-CBB16E4B940 S15@2025 | W02 | 807-8CF909807D0 S17@2009 | S18@2023 | 807-4C96DEC3419 807-B37269000C7 807-7DD18B48C44 807-409FC6F84B5 | 807-44C0DFCEF97 S9@2023 | 807-0C6CE01865F | S19@2024 |
| PT | Portugal | S1@2012 | W02 | 620-217A1CA4FE8 620-E0B2BCA865E S20@2018 S21@2023 | 620-6861F4E5D27 S3@2022 | W02 | W02 | W02 | – | W02 | S7@2021 | S8@2021 | S9@2023 | W02 | W02 | 620-524DB804C1D | 620-B3F8285B90F S12@2024 | 620-A80E0A2AEA8 620-39338B759BA S13@2022 | S14@2024 | 620-FBEA838535E | – | – | – | 620-296D0744238 S15@2025 | W02 | 620-635756A2AE4 S17@2009 | S18@2023 | S22@2024 | S9@2023 | – | 620-F0F7E5A28F4 620-F48606E4E68 620-FC334485B35 620-7AFB69A3E41 620-7E0C16F2457 620-CE18A3B4C16 620-06BC8FD4D9A 620-0999104C4E2 S19@2023 |
| SM | San Marino | – | 674-73E0FC226E3 S2@2025 | W02 | S3@2002 | – | S5@2025 | W02 | – | W02 | W02 | – | – | S10@2023 | W02 | – | 674-AAA98D3DA78 S12@2024 | – | 674-914D2B741BF S14@2024 | – | – | 674-3175C84D923 | – | S15@2025 | S16@2025 | W02 | – | 674-C6C4A2240EB S22@2005 | – | – | 674-AAA98D3DA78 |
| RS | Serbia | – | 688-E1E4DA3B72F 688-7A12F1E05E3 S2@2025 | 688-C9F2B4691F0 S20@2010 | S3@2023 | S4@2024 | 688-B81DDA8600F S5@2025 | – | W02 | W02 | W02 | W02 | S9@2024 | 688-E1566A1BE2F S10@2023 | W02 | 688-E4DBCA30ED8 | W02 | 688-1A8427EE701 688-E71A32AE8AA S13@2022 | S14@2024 | – | – | – | – | 688-190E9BE7751 688-B9A5091BADD 688-B25B5BE74C9 S15@2025 | W02 | S17@2009 | S18@2024 | W02 | S9@2024 | 688-025B7FC38EE | 688-D149BD286DB 688-16E3B12E3E7 688-4F49D18F3BD 688-1DAD959CAB8 S19@2024 |
| SI | Slovenia | S1@2012 | 705-3F40C5B8112 705-34045B66B77 S2@2025 | W02 | 705-588FFC5B8BE 705-B41AFDC03BB S3@2023 | W02 | 705-588FFC5B8BE S5@2025 | S6@2025 | W02 | W02 | W02 | W02 | S9@2024 | 705-2F607BE9B2B S10@2023 | W02 | 705-4734947BF01 | 705-350FC6E0ED5 S12@2024 | 705-FCEA8F5A8A3 705-F05BCC229C9 705-207DFCCB0DC S13@2022 | 705-1796BBD4B4C S14@2024 | – | – | 705-E50712D6D3D 705-D242C523BAF | – | 705-76791FD9AE7 705-87DDC1B16BE S15@2025 | W02 | 705-D9B61E97530 705-30B2D34C3A6 S17@2009 | S18@2024 | 705-AABA17A5244 705-80C8471A569 705-79A9FE99AA0 705-B2D1D1CD8CB 705-6CBBB968801 705-6C7B7D03A98 S22@2024 | S9@2024 | – | 705-053C74DCA85 705-B7423BB4F9A 705-3A14EC3C2AB 705-B0035ED802D 705-27E235CA05A 705-4C5D4778874 705-36E3EAB042C S19@2023 |
| ES | Spain | S1@2012 | W02 | W02 | S3@2023 | W02 | 724-475F296C44A S5@2025 | 724-B897FEFA5D5 S6@2025 | – | W02 | W02 | S8@2021 | S9@2024 | W02 | W02 | 724-1DC6F80927F 724-6C57897A5E2 724-6289D2C03AF | 724-F827AB6D979 S12@2024 | 724-B98C08F764A 724-A01FBF2130A S13@2022 | S14@2024 | – | – | 724-756F16FBC03 | – | 724-067A70124CE S15@2025 | 724-3DB44D74DC4 S16@2025 | 724-E78EA3731EA 724-DAC6E021165 S17@2009 | S18@2024 | 724-A33E1FBAE2E 724-94CA8CC703E 724-C4B265764F3 S22@2024 | S9@2024 | – | 724-11A56317120 724-FAA1F024945 724-D6CB79CEBFA 724-BF21E8B630F 724-D28718E347A 724-71D87F6733A 724-CE2499EB09C 724-50DD2699BE7 S19@2023 |
| AT | Austria | S1@2012 | 040-F522DE85859 040-81413F5A6A6 S2@2025 | S20@2019 S21@2017 | S3@2023 | W02 | 040-FF4675BA502 S5@2025 | S6@2024 | 040-3A2A9E2DC23 | W02 | – | 040-AC4C0A66F7F S8@2021 | S9@2025 | 040-797034D9780 S10@2023 | W02 | W02 | 040-9DE7EB31822 S12@2025 | 040-8ABB52B7DE5 S13@2022 | 040-797034D9780 040-984CA800DE6 S14@2024 | – | W02 | – | – | 040-FF4675BA502 S15@2025 | W02 | 040-85C479CE075 040-8001CD463C9 S17@2009 | S18@2025 | 040-A41F7A63810 040-12892CCAF71 040-E1DDA7F19A3 S22@2025 | W02 | – | 040-D43F7CCD67E 040-44ADECF7CFD 040-B9579299EC7 040-0A2462E2E68 S19@2023 |
| BE | Belgium | S1@2012 | W02 | W02 | S3@2021 | S4@2023 | 056-C2E63B57878 S5@2025 | W02 | 056-AC6F20B489C | W02 | S7@2021 | S8@2021 | S9@2025 | S10@2023 | W02 | – | 056-7D3DBF2BA20 S12@2024 | 056-1DB5A13E0AE 056-FB769B459BC S13@2022 | W02 | – | – | W02 | – | 056-DAAABE8EFBA 056-B8F63999F25 S15@2025 | W02 | 056-2D5D702FE7F S17@2009 | S18@2025 | 056-123B1ED88A3 S22@2024 | S9@2025 | – | W02 |
| FR | France | S1@2012 | W02 | W02 | S3@2023 | S4@2024 | W02 | S6@2024 | – | W02 | 250-2B1CB47DFC6 S7@2021 | W02 | 250-755D41C7D5F S9@2025 | 250-F4F90263CAA 250-20D0434EE92 S10@2023 | W02 | – | W02 | 250-A05568C579C S13@2022 | 250-C83D7678CB8 S14@2024 | – | – | W02 | – | W02 | W02 | S17@2009 | S18@2025 | 250-04EB6F2CA56 250-222F88EFE8A 250-706D09C0F9C S22@2024 | 250-D606B4E2D5A S9@2025 | – | W02 |
| DE | Germany | S1@2012 | S2@2025 | 276-34602F1F28B 276-4937029E4AA S20@2019 S21@2024 | S3@2023 | S4@2024 | W02 | 276-7EAC20B4D0D S6@2025 | – | W02 | W02 | S8@2021 | S9@2025 | W02 | W02 | S11@2011 | S12@2024 | 276-5DD5AFB818C 276-270BB17FE50 276-4D793704849 S13@2022 | W02 | – | – | W02 | – | W02 | W02 | S17@2009 | S18@2025 | 276-B470D902B7E 276-B7774E1A898 S22@2025 | S9@2025 | 276-A88CB07C7CA | 276-988ABFC0DEB 276-2A25737FC56 276-26841AB597F 276-258CEAEC82C 276-97CD7E23864 276-43116C1775B 276-313094B1BAF 276-69127D4DE1A 276-27CFE15E737 276-7910FFAE7D7 S19@2023 |
| LI | Liechtenstein | 438-9D8F783D362 | 438-BBEFB096CDC S2@2025 | – | S3@2021 | S4@2024 | S5@2025 | S6@2024 | W02 | W02 | W02 | – | – | – | W02 | 438-BF428D991DC | S12@2024 | – | S14@2024 | – | – | – | – | S15@2025 | S16@2025 | 438-85842FBCEED | – | 438-71047C0EA52 | – | 438-BF428D991DC | 438-067CD11CF27 S19@2023 |
| LU | Luxembourg | S1@2012 | 442-7B009DED455 442-3DF3E9DCC11 442-52313A1D6A2 S2@2025 | W02 | S3@2022 | S4@2024 | 442-1DAB89FAB1F 442-BEB76AFE04A 442-BF082DB7EE1 S5@2025 | W02 | – | W02 | W02 | S8@2021 | S9@2020 | S10@2023 | W02 | 442-30D71FBD1D8 | S12@2025 | 442-BE8AB20E831 S13@2022 | 442-8BF77087B57 S14@2024 | – | – | – | – | 442-7750680BF9E 442-256E81374D1 S15@2025 | W02 | 442-C7B79208BB1 S17@2009 | S18@2020 | S22@2025 | S9@2020 | – | 442-F67C4DF3731 S19@2023 |
| MC | Monaco | – | S2@2025 | – | S3@2001 | – | S5@2025 | S6@2019 | – | W02 | 492-1752EA61FAD | – | – | S10@2023 | W02 | – | 492-27220F404A6 S12@2024 | – | S14@2024 | – | – | – | – | S15@2025 | W02 | – | – | S22@2025 | – | – | 492-32C721DA9E9 S19@2005 |
| NL | Netherlands | 528-45EF66860A6 S1@2012 | 528-A80CC719973 528-74406E9591A S2@2025 | 528-015564AAF71 528-38416F1C156 528-212CB90C30C S20@2019 S21@2024 | S3@2023 | 528-3423CB856CC S4@2022 | S5@2025 | S6@2025 | – | W02 | 528-32C57306D71 S7@2021 | 528-A0A8E013ED2 S8@2021 | S9@2025 | W02 | W02 | – | S12@2024 | 528-BADD370E4E2 528-65FC62B7C1A S13@2022 | W02 | – | – | W02 | – | 528-7F3EFCDE738 528-BE3CEFA42B7 528-3DDAE56FC3A S15@2025 | S16@2025 | S17@2009 | S18@2025 | 528-F1C7EA39A21 S22@1989 | S9@2025 | – | W02 |
| CH | Switzerland | – | S2@2025 | W02 | W02 | 756-6AD33F638AC S4@2022 | S5@2025 | 756-06E1E52211D 756-32C607E4826 S6@2025 | – | W02 | – | 756-16712DEB901 S8@2021 | S9@2025 | 756-3CA8E8D06EC S10@2023 | W02 | 756-AA7C0C10909 756-589E832C3CA S11@2011 | 756-C4CCA8CFE51 S12@2025 | 756-445609C14EC 756-636D3F0B3A6 756-2E57C3FD085 S13@2022 | 756-93C42D799C4 756-678AA7D75FB S14@2024 | – | – | W02 | – | S15@2025 | 756-49887D45B28 S16@2025 | S17@2009 | S18@2025 | 756-7A361A3C321 756-B45E198F779 S22@2015 | W02 | – | 756-993BBA719DC 756-B79881954D5 756-1B50915AEC0 S19@2023 |
| AU | Australia | – | 036-69D9265DFF9 036-C91228EACDF S2@2025 | 036-F41155C34DB 036-FBECB3C38A4 S20@2018 S21@2024 | W02 | W02 | W02 | 036-914CAF39294 036-59BEA24163C 036-EB56E7D15BE 036-7F9E44A60C7 036-C5C9122640D 036-51A82A5B790 036-AC10B10A9FE S6@2025 | W02 | W02 | S7@2021 | – | 036-E1CC577B270 036-2384A2DB2EE 036-E19F6825C3E S9@2025 | 036-E6EB62CC430 036-CF10B2F7CB9 S10@2023 | W02 | W02 | W02 | 036-636C0C9759E 036-92F2F0FBB07 S13@2022 | W02 | 036-AB8AFC3B30F 036-17367AA10C7 | 036-6AB8AD949B4 | W02 | – | 036-FB37640ED21 036-0F99074E083 036-998ECA60D42 036-74B00FB2AF4 S15@2025 | S16@2025 | 036-B383FC1DE49 S17@2009 | S18@2025 | 036-2858CF414D9 036-26491EB78AA 036-EF099AD775D S22@2024 | W02 | – | W02 |
| CX | Christmas Island | – | 162-584418888D2 162-31358FF452B | 162-D1520B6B2A0 | – | – | – | – | – | 162-F5FE2094490 | – | – | – | – | – | 162-B577D2357AD 162-13718DBAC2C 162-31FF40C323D 162-1AC057B9787 | – | 162-6E6761591E8 162-8B636C6A789 | 162-B93D9E361FC | 162-628770F9D86 | – | – | – | 162-700A5A3A467 162-DA3C5136024 | W02 | – | – | – | 162-31FF40C323D | – | – |
| CC | Cocos (Keeling) Islands | 166-F3AC01692CE 166-8E2BBBB5986 | – | – | – | – | – | – | – | 166-6D00CC47D77 | – | – | – | – | – | 166-B50B7E0CDE1 166-501C64BC69E 166-922321C2183 | – | 166-77800235931 | 166-6A29C4BD471 | – | – | – | – | 166-8A25F51EC5A 166-919C38B9B5E | W02 | – | – | – | 166-26D4E457D43 | – | – |
| HM | Heard Island and McDonald Islands | – | – | – | – | – | – | – | – | 334-C47FA031F3C | – | – | – | W02 | 334-5A4C6D1F769 | – | – | – | – | – | – | – | – | 334-130657BAC2E 334-30E0B514BC0 | – | 334-080F3084BC7 334-4F0B6B7EA96 334-09CFDE74128 334-CA4D15CD56C | – | – | – | – | – |
| NZ | New Zealand | – | S2@2025 | 554-79686CD8223 S20@2020 S21@2019 | W02 | S4@2024 | W02 | W02 | W02 | W02 | S7@2021 | S8@1998 | 554-DCCDBA0F3AE 554-490990BD15B 554-8B5634A2EA4 S9@2023 | 554-FC45CEFCFA4 S10@2023 | W02 | W02 | S12@2024 | 554-8E94D6C0AF3 554-D32E037443B S13@2022 | S14@2024 | 554-184C8C39572 | 554-7DC60A717D3 554-F554E7F5E0F 554-DAD0B6C63A5 | W02 | 554-791050F1AE1 | 554-6D0F3A3A641 554-8188EB60A21 554-C183307819D S15@2025 | S16@2025 | 554-5639859FDE4 554-D0F632C65D6 S17@2009 | 554-A329729FCF8 554-E695C33A55D S18@2023 | 554-BEA0DEEAD9D S22@2012 | W02 | 554-BF0083EE2DF | W02 |
| NF | Norfolk Island | – | 574-BF39849B381 574-BCE60647BB4 574-BFCB28E0F84 | – | – | – | – | – | – | 574-5ABF59CA77B 574-79BCAB92FD3 | – | – | – | 574-92C9EF535FA | 574-3DA86952F73 | 574-543CA7F07E2 | 574-EB8C7441091 574-B46002EC7F8 | – | 574-CAF7D43CDB9 574-6672E129397 574-83174431385 574-F88ED8F83B2 574-6965639D773 | – | – | – | – | 574-0826FD9943C 574-CF4A11A4CEF 574-2A1324A5437 574-12B2AEAFEED 574-C351DE0C67A 574-60D2BC328C6 | W02 | 574-ACE36A6B8FE 574-2468415DDE3 574-83174431385 574-60D2BC328C6 | – | 574-9166439C5F7 | 574-0D83AAB68A8 | – | – |
| FJ | Fiji | S1@2011 | 242-015FB964405 242-F54FAD622F3 242-3865AB17B5D 242-3A75EEAA5BC 242-B1261554BE2 242-8F1F2BB3793 242-B35A4931E3A 242-1E1C0C67332 S2@2025 | S21@1995 | 242-F3EF97FAA6B S3@2023 | 242-D5B9D237069 S4@2024 | W02 | 242-B1DFEE528C8 242-0FE70D1F0A6 242-35C7FB7212E 242-C5592CBCCFD 242-20C3CB652EA S6@2021 | 242-F0E94793B2F | W02 | 242-20C3CB652EA S7@2021 | – | 242-6B027DC4D88 S9@2025 | 242-5EF1E98B310 S10@2023 | W02 | 242-6B027DC4D88 242-BFDD1FC6E6B 242-4C933C6EF6C S11@2011 | 242-6B8AFA80052 S12@2024 | 242-69552DAC537 242-7FCC3836C9D S13@2022 | 242-6B8AFA80052 S14@2024 | 242-137C4B791A1 | – | 242-6E883F61900 | – | 242-22174D27375 S15@2025 | W02 | S17@2009 | S18@2025 | 242-4B25689D1AF 242-435E3FAE8B8 | 242-A0082C527ED S9@2025 | 242-5C381B32ECB 242-F7EC920A44D | 242-906F35B067D 242-9BFB7110F05 242-A647F745F45 242-AAC4A671942 |
| NC | New Caledonia | – | S2@2025 | S21@2015 | S3@2009 | W02 | S5@2025 | – | – | W02 | 540-0478E35250B S7@2021 | – | – | – | – | – | S12@2017 | 540-D93D38D4CC0 540-06565801E43 | S14@2024 | – | – | – | – | 540-7135D2D7CAE | S16@2025 | 540-8BDFC23CDAD | – | S22@2015 | – | – | – |
| PG | Papua New Guinea | – | S2@2025 | 598-28A87FBBDF9 S21@1993 | W02 | 598-95ECBB54111 S4@2020 | W02 | 598-7473FDFE356 598-F6FAAC1353C 598-47FF0BD69B9 598-0EE45CFD04E 598-ACE0188E967 598-1F1757A2595 S6@2023 | – | W02 | S7@2021 | – | S9@2024 | S10@2023 | W02 | 598-522837432C8 598-EF8CD7D7A5E 598-905D9034EF8 598-450D1BB047B 598-B29435C8082 | 598-6120E218EAB 598-CB7C254690A S12@2024 | 598-A542190A710 598-569A834997A 598-B8648088662 S13@2022 | 598-ACC3A5947ED 598-2C9C0AB211D 598-FCC27BF9654 598-022537D51D2 598-222EAC42F29 S14@2024 | – | – | W02 | 598-241E843CED5 | 598-670B0C78F41 S15@2025 | 598-9222D356AF5 598-36B34E79073 598-19C301C04E4 598-20965FCE826 S16@2025 | 598-8C3BE85D194 S17@2009 | 598-BF68EFA2C85 S18@2024 | 598-2DF5D4347C4 598-AAC0E64697C 598-F3A96DA7414 | S9@2024 | – | W02 |
| SB | Solomon Islands | 090-D2FD6F3086A S1@2008 | 090-5B5761DFD6E 090-BF3EFBE26A9 S2@2025 | – | 090-9728FADD0F8 090-7F9558CCF62 S3@2008 | 090-7DB7E2AFAE1 S4@2018 | S5@2025 | S6@2024 | – | W02 | W02 | – | 090-4B249BFD688 090-11195825E9F 090-AF2EA3A77FC S9@2025 | S10@2023 | W02 | 090-5750FEA6BCD 090-3D14FF19E5C 090-7C40D022197 090-5EA81EA92D5 090-27147E95FDD 090-DCB33F5E39D S11@2011 | 090-B233A2D0617 S12@2024 | 090-CFAA4DC24C1 090-9FA1FEE1927 090-2BA823CE1AA S13@2022 | 090-4D92C939051 090-083A641C40F 090-29D7F4D2F0C 090-F77C1065F3E S14@2024 | – | – | W02 | 090-72D20651A73 | 090-A22F1D41E55 090-05009838510 090-7502814EF42 090-AA38A1F2F0A S15@2025 | 090-BD9142F8029 090-DD78297683B S16@2025 | 090-449FE99D49E S17@2009 | 090-3AD3625F732 090-E093D03C728 090-449FE99D49E 090-70EFB848497 S18@2025 | W02 | S9@2025 | 090-9F99C6F7193 | 090-21947960B47 090-C186D451750 090-60225939636 |
| VU | Vanuatu | S1@2009 | W02 | – | S3@2020 | S4@2018 | W02 | S6@2017 | 548-C1DE26F6FD9 | W02 | S7@2021 | – | 548-532C59A12E9 S9@2023 | S10@2023 | W02 | W02 | S12@2015 | 548-7AD9C378BC6 | 548-20AFE329C2D 548-975EC8BF704 548-4358DF08D1B 548-3E8C6CEBB6C S14@2024 | W02 | – | W02 | – | S15@2025 | S16@2025 | S17@2009 | 548-D06C01987F5 548-5138810450D S18@2023 | 548-5F3F676EEA9 | S9@2023 | 548-3B3FC58C508 548-C8B17B43394 548-811A16B9798 548-27C4DA4A74E | 548-52C7BB61DC5 548-158DCEEC586 548-9F532FCB3FB |
| GU | Guam | – | W02 | – | W02 | – | 316-E38F03F1A25 316-3C702BC82F7 S5@2025 | – | – | W02 | S7@2021 | – | – | 316-ABA66592572 316-8C229606C72 316-7B318B2A630 316-D6E1D2639B0 316-4C9BBC1F8F3 316-24C59D3B5DF S10@2023 | 316-E8576FB39EE 316-D2ED171BF00 316-8C229606C72 | 316-CC6EB8ADFA0 316-5E198413300 | S12@2017 | – | W02 | 316-24C59D3B5DF 316-B66E735005A | – | – | – | S15@2025 | 316-838AA41CCF2 S16@2025 | 316-32304E91367 316-E4E80AFE8D7 | – | 316-F7CD02EFF24 316-FA1A6B99A9B S22@1980 | 316-E18EF35CA9A | – | S19@2005 |
| KI | Kiribati | S1@2008 | 296-38BEB270CE5 S2@2025 | – | 296-FDFCC6CDE72 S3@2012 | W02 | W02 | – | 296-B94EA3D2E9F 296-25DE64F486B 296-67BCC2AB0B2 296-AFB494B7965 | W02 | W02 | – | 296-B7A4AC6B41D 296-F85EA561993 S9@2025 | S10@2023 | W02 | 296-E49B2984B35 | 296-272055A38A2 296-3A6624A98E0 S12@2024 | – | 296-9C8EE934501 296-0DAB0E1BB65 296-EEF12951BF0 296-168B221FA5E 296-1D7EA2FD095 S14@2024 | W02 | – | – | – | 296-8669A48CB68 296-A9465C47FE6 S15@2025 | W02 | W02 | S18@2025 | 296-8F4682EF6A0 | S9@2025 | – | 296-272055A38A2 296-F64C7040FC0 |
| MH | Marshall Islands | S1@2014 | 584-97DC1CDB530 S2@2025 | – | S3@1994 | S4@2022 | 584-E9286224F83 S5@2025 | 584-3DBA131B81D | – | W02 | W02 | – | 584-96A72357410 584-C6B754B94C4 | S10@2023 | W02 | 584-5D0D13FBAAD 584-07D276F56B7 584-249D51DF547 S11@2011 | W02 | – | W02 | – | – | – | – | S15@2025 | S16@2025 | 584-8AD9309F56F 584-72E074E1EEA 584-01B5F4C74CB S17@2009 | 584-B2D2EECF11F | – | – | 584-EE644D7D273 584-127B5A6772B | 584-0EDA965C377 |
| FM | Micronesia | 583-D9EB83AC29E 583-34BCD1C0DE3 S1@2014 | 583-5F0B415CD90 S2@2025 | – | S3@2019 | S4@2018 | S5@2025 | S6@2024 | – | W02 | W02 | – | S9@2009 | 583-66B1CA04C69 S10@2023 | W02 | 583-E856A54609E 583-9ACC2C9A2D3 | 583-804C5D5FA1E 583-21BF9E69F56 S12@2024 | – | 583-0F5C52438DD S14@2020 | – | – | – | – | S15@2025 | W02 | 583-CD850D4140A S17@2009 | S18@2009 | – | S9@2009 | – | 583-0CB2631B9B8 583-F17ACA1A32F 583-21BF9E69F56 |
| NR | Nauru | – | W02 | – | – | W02 | 520-B7BFF48FA36 520-959689080D6 520-204C523193F S5@2025 | 520-860E78A9C48 | 520-39F6698F7A0 520-1AB78E4F8F3 | W02 | W02 | – | – | S10@2023 | W02 | 520-6A435E8ACAA 520-31EFBC5B2C9 | 540-0478E35250B 520-6BD8B60A82E S12@2024 | 520-214D2ACE454 540-0478E35250B | 520-F64EE2837D1 520-BCD15CF21C5 S14@2024 | 520-B7BFF48FA36 520-E570DB13646 | – | – | – | 520-B7BFF48FA36 520-818561CD32F 520-1396B6A97F6 520-51E0373C9D3 S15@2025 | 520-648DC1B8B58 S16@2025 | 520-1CC80F1699E | – | – | – | – | – |
| MP | Northern Mariana Islands | – | W02 | – | – | – | 580-250ADAC01DC | – | – | W02 | W02 | – | – | 580-038902CC04E S10@2023 | – | – | S12@1990 | – | W02 | – | – | – | – | – | S16@2025 | 580-E2EFEEC8FE1 | – | – | – | – | – |
| PW | Palau | S1@2013 | 585-D968C40665C S2@2025 | – | 585-954433C9C2B S3@2018 | – | W02 | 585-E0608FAEC48 | – | W02 | W02 | – | – | S10@2023 | W02 | 585-0456D070F1E | S12@2024 | – | 585-AFF9D672249 585-63DF91FA812 585-F2F6479E9EF S14@2024 | – | – | – | – | S15@2025 | S16@2025 | – | – | – | – | 585-83B9EBE6236 | – |
| UM | United States Minor Outlying Islands | – | – | – | – | – | – | – | – | 581-EFB3BB070DF | W02 | – | – | W02 | – | – | – | CT-581-79EABD8E9D | – | – | – | – | – | – | – | – | – | – | – | – | – |
| AS | American Samoa | – | S2@2025 | – | S3@2018 | – | 016-4B4D297FFEE S5@2025 | – | – | W02 | W02 | – | – | S10@2023 | W02 | – | S12@1990 | – | S14@2024 | – | – | – | – | S15@2025 | S16@2025 | 016-EDE64F73AD5 S17@2009 | – | – | – | – | S19@2005 |
| CK | Cook Islands | – | W02 | – | – | W02 | 184-3792E7EEF8D | – | 184-85D516D2311 184-DC1D442FFA1 | W02 | W02 | – | 184-81A7F0A10B7 | – | W02 | W02 | – | 184-2847F3EC36D | CT-184-1006E647D6 184-8A3A4373D63 | W02 | – | 184-0DB148F9D6F | – | 184-A859C18CBFA 184-A80D42BD75F 184-9FC6738D7DF 184-7B29810D0C3 184-CCEC52DC12E | W02 | – | 184-D5CED360345 | 184-7806DB9741A | – | – | 184-3C1889354F2 184-13A4A5A33C8 184-DF423F94B9C 184-A6B31398CE7 |
| PF | French Polynesia | – | S2@2025 | – | S3@2009 | – | S5@2025 | – | – | W02 | 540-0478E35250B S7@2021 | – | – | – | 258-4283DEE2F54 | – | S12@2017 | 258-7A0BC9656C4 | W02 | – | – | – | – | – | S16@2025 | 258-B7C52395D6A | – | – | – | – | – |
| NU | Niue | – | W02 | – | – | – | – | 570-AFA90193F3E | 570-21B168F073C | W02 | W02 | – | – | – | W02 | 570-9619752D564 | 570-F51DE231E42 570-98D086DEF17 | – | 570-113029D4AEF 570-FFA598F7801 | 570-E69DBEB1F8E | – | – | – | 570-6D890F0C5A5 570-0379A6F49BD 570-29638C1CCBB | W02 | W02 | – | – | – | – | 570-39BEC0F7D37 570-22A26C4CD9B 570-43EDFAE3B26 570-560421E2352 570-F7F52687C95 |
| PN | Pitcairn | – | – | – | – | – | 612-6AE5AB0695C 612-501CAE4909D | – | – | W02 | W02 | – | – | – | W02 | – | – | 612-C67C3BE150C | – | – | – | – | – | W02 | 612-2CAD523BC6B | – | – | – | – | – | – |
| WS | Samoa | 882-B61FAD81CD9 S1@2000 | 882-4D72F4955DB S2@2025 | – | S3@2018 | W02 | W02 | W02 | 882-A8F58FF8E1E 882-6B90DF6C94B | W02 | W02 | – | S9@2023 | S10@2023 | W02 | W02 | S12@2014 | 882-F6F66A0198D 882-3C905D6AB58 | W02 | 882-112D1636637 | – | – | – | 882-786185307D8 882-4379C96F958 882-1A089418948 S15@2025 | 882-3F6D8FF7214 882-F75B4218ABE 882-6E91EFD96DB S16@2025 | W02 | 882-C036510B92C 882-49E8669B8C0 882-EDB441A158F S18@2023 | 882-CEB38E90467 | S9@2023 | 882-E1FC5C8BB93 | 882-C02F8443BFA 882-26E5701026C |
| TK | Tokelau | – | W02 | – | – | – | 772-B48D50F0B3F | – | 772-B48D50F0B3F | W02 | W02 | – | – | – | W02 | 772-27EC8F1461B | 772-81101232AD7 | – | 772-363D00B9CE9 772-2C698818C35 | – | – | – | – | 772-97D924A6C68 772-38D1FE10B61 772-B9C6F30B85E | W02 | 772-27EC8F1461B 772-AAAB4B4EA0C | – | – | – | – | – |
| TO | Tonga | S1@2009 | 776-BCDB5FBBB50 776-41073F5DB94 S2@2025 | – | S3@2019 | S4@2024 | 776-B48D3702548 776-1DE668FB066 S5@2025 | S6@2025 | 776-E9D404FC9DB | W02 | W02 | – | W02 | S10@2023 | W02 | W02 | 776-BF193D9CCE1 776-020C1130900 S12@2024 | 776-5361472FE82 776-0F9C8CA407E | S14@2024 | 776-C414D02FECF | – | – | – | 776-CC41E044147 776-D77BEDD460A 776-B74E8390EFC S15@2025 | 776-1D7502B0EC7 776-A8FC0C72AAD 776-01DA655BDA6 S16@2025 | W02 | 776-7A74BBB177C 776-9A06681DD7A S18@2024 | – | S9@2024 | 776-D8CE33D53D8 | 776-BF193D9CCE1 |
| TV | Tuvalu | 798-0D2681EBDFE S1@2007 | 798-8549E6224A5 S2@2025 | – | S3@2012 | S4@2022 | S5@2025 | 798-4200C72BA23 | – | W02 | W02 | – | – | S10@2023 | W02 | W02 | 798-C5C2B20B716 S12@2017 | 798-A4308E204DC | 798-681DB273BEF S14@2024 | – | – | – | – | W02 | 798-A5BA8AF5600 798-78BEA5D7C55 S16@2025 | 798-D9510E3ED37 798-F2BA9B0DCA8 798-877FC5DAE7E 798-78AD203B0E6 798-16506E02291 798-9B3D687CE66 | – | – | – | – | – |
| WF | Wallis and Futuna Islands | – | – | – | – | – | – | – | – | W02 | W02 | – | – | – | – | – | – | 876-247C979197D | 876-4699D593D1B | – | – | – | – | 876-43E0BEEB663 | – | – | – | – | – | – | – |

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
