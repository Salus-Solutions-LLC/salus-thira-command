"""Populate the approved Salus Protection Advisor DOCX report template."""

from __future__ import annotations

import os
import json
import io
import zipfile
from copy import deepcopy
from pathlib import Path

from protection_advisor_report_contract import ProtectionAdvisorReportContext

_TEMPLATE_NAME = "Protection Advisor Report Template.docx"
_INSERT_MARKER = "(insert Protective Advisor report part 1 and protective advisor report part 2 here)"


def _primary_service_label(primary: dict) -> str:
    title = str(primary.get("title") or "a qualification and validation review").strip()
    level = primary.get("level")
    if not level or f"Level {level}" in title:
        return title
    level_name = str(primary.get("level_name") or "").strip()
    suffix = "" if not level_name or level_name == f"Level {level}" else f" ({level_name})"
    return f"{title} at Level {level}{suffix}"


_BOARD_REPORTS = (
    ("SalINTEL™", "Evidence and context", "Documents the agreed boundary, available sources, relevant operating context, corroborated facts, contradictions, and material unknowns. The Board can see what is known and what still needs verification."),
    ("SalTHIRA™", "Threats, hazards, and capability", "Uses the Salus six-step method to frame credible scenarios, consequences, capability targets, current evidence, and priority gaps. It distinguishes screening from a validated risk conclusion."),
    ("SalOPS™", "Operational choices", "Shows practical response and improvement options, accountable owners, dependencies, sequencing, and measures for execution. Specialist or implementation work is separately scoped and authorized."),
    ("SalCAPA™", "Integrated client report", "Connects the three internal analytical records into one traceable leadership report: priorities, alternatives, resource questions, milestones, and the evidence needed to prove improvement."),
)

_ASSESSMENT_LEVELS = (
    ("Level 1 — establish the baseline", "Review the agreed existing records and questionnaire responses; identify supported facts, assumptions, gaps, priority scenarios, and a practical action sequence. No site performance or control effectiveness is certified from this desk-based baseline."),
    ("Level 2 — validate the baseline", "After a qualified Level 1, use agreed visits, interviews, selected records, observations, or targeted checks to test material assumptions and revise the integrated report and internal analytical records. The exact validation methods depend on the approved scope."),
    ("Level 3 — test and assure", "After a qualified Level 2, use separately approved specialist work, exercises, technical tests, or retests on named high-consequence decisions. Record performance evidence, residual uncertainty, and corrective actions in the updated integrated report."),
)

_ASSESSMENT_PATHS = (
    ("Level 1A", "One integrated site or function. The first Level 1A Access assessment is the bounded $1,500 prepaid source baseline with two priority scenarios, a capability screen, one integrated client report, and an action checklist. Additional work is discussed and priced after the qualified first report."),
    ("Level 1B", "Two named sites or materially different operating profiles. Provide distinct findings and a comparison of shared versus local risks, dependencies, and priorities."),
    ("Level 1C", "A defined multi-site or cross-functional slice. Map common resources, concentration points, and site or function priorities without treating the whole enterprise as assessed."),
    ("Level 2A", "Targeted validation of the qualified Level 1A unit. Test selected assumptions through approved interviews, observations, records, or demonstrations and revise the integrated report."),
    ("Level 2B", "Validation across the qualified Level 1B sites or complex unit, including shared interfaces; revise local and common findings, capability targets, and choices."),
    ("Level 2C", "Scoped validation of portfolio decision questions at sampled or named units within the qualified Level 1C boundary; revise governance and sequence."),
    ("Level 3A", "Approved specialist, technical, or exercise module for the qualified Level 2A unit, with test or retest evidence and an updated integrated report."),
    ("Level 3B", "Approved multidisciplinary or cross-unit modules for the qualified Level 2B boundary; test dependencies and coordination, then update the integrated report."),
    ("Level 3C", "Approved compound-scenario and specialist assurance across the named Level 2C slice; support strategy, residual-risk, and resource decisions with traceable evidence."),
)

_LEVEL1A_VALUE_NOTICE = ("For a very small organization fitting one named unit, Level 1A may assess nearly its whole operation at source-review depth. For a larger or more complex organization, it is an initial assessment and Board decision paper. Neither is a completeness percentage or Level 2/3 validation.")

_BOARD_DECISION_NOTICE = (
    "This paper frames an investment decision; it does not establish that a specific threat, "
    "failure, loss, compliance breach, or return on investment has been proven. The Board should "
    "approve only the next bounded assessment and its decision owner, evidence access, and budget. "
    "Later validation or specialist work follows a separately scoped decision after prior-level findings."
)


def _add_bullets(document, items) -> None:
    from docx.shared import Pt
    for index, item in enumerate(items):
        # The approved production template may not define Word's built-in
        # "List Bullet" style. Use a plain paragraph with an explicit bullet so
        # rendering remains deterministic across approved and smoke templates.
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.keep_together = True
        paragraph.paragraph_format.space_before = Pt(5 if index == 0 else 0)
        paragraph.paragraph_format.space_after = Pt(5)
        paragraph.add_run("\u2022 " + str(item))


def _sequence_rows(package):
    """Use the recommended service's own purpose in both report formats."""
    services = [package.get("primary_service") or {}, *(package.get("services") or [])]
    summaries = {str(service.get("title", "")).strip(): str(service.get("summary", "")).strip()
                 for service in services if service.get("title") and service.get("summary")}
    rows = []
    for index, label in enumerate(package.get("sequence") or [], 1):
        name = str(label).split(" — Level", 1)[0].split(" - Level", 1)[0].strip()
        first_summary = str((package.get("primary_service") or {}).get("summary", "")).strip() if index == 1 else ""
        fallback = (
            "Check selected Level 1 questions through approved visits, interviews or records."
            if index == 2 else
            "Use separately approved specialist work or testing to support a named decision."
            if index == 3 else
            "Confirm the scope and document the decision."
        )
        rows.append((index, label, first_summary or summaries.get(name) or fallback))
    return rows


def _mission_rows(scores):
    rows = []
    for area in ("Prevention", "Protection", "Mitigation", "Response", "Recovery"):
        score = scores.get(area)
        interpretation = "Insufficient information" if score is None else "Higher reported need" if score >= 60 else "Some reported need" if score >= 35 else "Limited reported need"
        rows.append((area, "Unknown" if score is None else f"{int(score)} / 100", interpretation))
    return rows


def _service_rows(package):
    rows = tuple((item.get("title", "Service"), "Separate quote if suitable", item.get("why", "")) for item in package.get("services") or [])
    return rows or (("None identified yet", "To discuss", "Salus will review any separate service need with the Protected Member."),)


def _add_table(document, headers, rows, widths=None):
    from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor

    table = document.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    if widths:
        for index, width in enumerate(widths):
            table.columns[index].width = Inches(width)
    header = table.rows[0]
    header_properties = header._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    header_properties.append(repeat)
    for index, title in enumerate(headers):
        cell = header.cells[index]
        cell.paragraphs[0].paragraph_format.keep_with_next = True
        if widths:
            cell.width = Inches(widths[index])
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), "17365D")
        cell._tc.get_or_add_tcPr().append(shading)
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(str(title))
        run.bold = True
        run.font.name = "Arial"
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(255, 255, 255)
    for row_index, values in enumerate(rows):
        row = table.add_row()
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        cells = row.cells
        for index, value in enumerate(values):
            cell = cells[index]
            if widths:
                cell.width = Inches(widths[index])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if row_index % 2:
                shading = OxmlElement("w:shd")
                shading.set(qn("w:fill"), "F5F8FA")
                cell._tc.get_or_add_tcPr().append(shading)
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            run = paragraph.add_run(str(value))
            run.font.name = "Times New Roman"
            run.font.size = Pt(9.5)
    return table


def _professional_body(document, fields, result, package) -> None:
    """Write the approved client-report architecture from governed model data."""
    from docx.shared import Pt, RGBColor
    normal = document.styles["Normal"].paragraph_format
    normal.space_before = Pt(0)
    normal.space_after = Pt(8)
    normal.line_spacing = 1.18
    for style_name, before, after in (("Heading 1", 12, 12), ("Heading 2", 12, 6)):
        heading_style = document.styles[style_name]
        heading_style.paragraph_format.keep_with_next = True
        heading_style.paragraph_format.space_before = Pt(before)
        heading_style.paragraph_format.space_after = Pt(after)
        heading_style.font.color.rgb = RGBColor(23, 54, 93)
    scores = result.get("mission_area_scores") or {}
    capabilities = result.get("priority_capabilities") or []
    gaps = result.get("information_gaps") or []
    attention = result.get("attention_topics") or []
    primary = package.get("primary_service") or {}

    document.add_heading("Protection Advisor Scope and Readiness Report", level=1)
    document.add_paragraph("Preliminary profile and proposed Level 1 SalCAPA package for Salus review")
    _add_table(document, ("Report detail", "Value"), (
        ("Protected Member code name", fields["ClientCodeName"]),
        ("Project code name", fields["ProjectCodeName"]),
        ("Report reference", fields["ReportReference"]),
        ("Prepared", fields["GeneratedAt"]),
        ("Handling", "CUI review requested" if fields["InformationClassificationHandling"] == "CUI" else fields["InformationClassificationHandling"]),
        ("Status", "Preliminary - Salus professional review required"),
    ), widths=(2.05, 4.35))

    document.add_heading("Executive Summary", level=1)
    document.add_paragraph(
        f"The questionnaire recorded {result.get('strength_count', 0)} positive indicators, "
        f"{result.get('attention_count', 0)} conditions requiring attention, and "
        f"{result.get('information_gap_count', 0)} unknown answers. "
        "Topics not asked about also remain unassessed. These results support a connected review of protection, preparedness, continuity, "
        "response, and recovery rather than isolated corrective projects."
    )
    if capabilities:
        names = ", ".join(str(item.get("capability", "")).strip() for item in capabilities[:3])
        document.add_paragraph(
            f"The highest preliminary capability priorities are {names}. These priorities "
            "identify where validation should begin; they do not establish that a particular "
            "threat, deficiency, or compliance failure exists."
        )
    if primary:
        document.add_paragraph(
            f"Salus recommends beginning with {_primary_service_label(primary)}. "
            f"{primary.get('summary', '')}"
        )

    document.add_heading("Board Decision Brief", level=1)
    document.add_paragraph(
        "Leadership is deciding whether to fund a defined first assessment that turns the "
        "reported concerns into an evidence-based safety, security, and wellbeing investment plan. "
        "The recommended approval is for the next bounded scope only; the questionnaire is a screen, "
        "not a finding that controls have failed."
    )
    document.add_paragraph(_BOARD_DECISION_NOTICE)
    document.add_paragraph(_LEVEL1A_VALUE_NOTICE)

    document.add_page_break()
    document.add_heading("Readiness Snapshot", level=1)
    _add_table(document, ("Measure", "Result", "Interpretation"), (
        ("Overall result", result.get("recommendation", "Professional review recommended"), "Preliminary decision-support result"),
        ("Positive indicators", result.get("strength_count", 0), "Reported practices that may support improvement"),
        ("Conditions requiring attention", result.get("attention_count", 0), "Potential gaps, weaknesses, or unvalidated capability"),
        ("Information gaps", result.get("information_gap_count", 0), "Unknowns that could materially change conclusions"),
        ("Core capability framework", result.get("core_capabilities_considered", 32), "Question mapping only; unasked capabilities are unassessed"),
    ), widths=(2.1, 1.35, 2.95))

    document.add_heading("Mission Area Profile", level=1)
    document.add_paragraph(
        "The five mission areas group work to prevent harm, protect people and assets, limit consequences, "
        "respond, and restore essential functions. These scores reflect reported need from answered questions only; "
        "they are not audit grades or measured capability. Higher values mean more reported need. "
        "Unknown answers and capabilities not asked about remain unassessed, not deficits."
    )
    _add_table(document, ("Mission area", "Reported need", "Preliminary interpretation"), _mission_rows(scores), widths=(2.0, 1.5, 2.9))
    document.add_heading("Primary Conclusions", level=1)
    _add_bullets(document, (
        "Leadership should treat protection, emergency planning, continuity, and capability validation as one integrated program.",
        "Reported capability should be tested against current plans, records, interviews, demonstrations, exercises, and site conditions.",
        "Decision authority, succession, escalation, dependencies, and alternate arrangements require explicit validation.",
        "Final findings, scope, price, and assurance statements require authorized Salus professional review.",
    ))

    document.add_heading("Priority Capability Findings", level=1)
    cap_rows = []
    for index, item in enumerate(capabilities, 1):
        cap_rows.append((
            index,
            item.get("capability", "Not stated"),
            item.get("need_score", ""),
            ", ".join(item.get("mission_areas") or []),
            "Information incomplete" if item.get("information_gap") else "Reported need",
        ))
    if not cap_rows:
        cap_rows.append(("—", "No capability ranking from this short screen", "Unknown", "All five areas", "Needs Level 1 evidence"))
    _add_table(document, ("Priority", "Capability", "Need", "Mission areas", "Basis"), cap_rows, widths=(.8, 1.9, .8, 1.6, 1.3))
    document.add_heading("Conditions Requiring Attention", level=1)
    _add_bullets(document, attention or ("No specific attention topics were preserved in this preliminary record.",))

    document.add_heading("Information Gaps", level=1)
    document.add_paragraph(
        "These unanswered or insufficiently supported issues could materially change the "
        "assessment and should be resolved before Salus issues a final opinion, scope, or price."
    )
    _add_bullets(document, gaps or ("No explicit information gap was recorded; professional validation is still required.",))
    document.add_heading("Evidence Needed", level=1)
    _add_bullets(document, (
        "Current emergency, continuity, communications, security, and recovery plans.",
        "Authority, succession, delegation, notification, and escalation records.",
        "Essential-function, dependency, vendor, utility, and restoration-priority information.",
        "Training, exercise, incident, corrective-action, maintenance, and inspection records.",
        "Relevant interviews, demonstrations, site observations, and current performance evidence.",
    ))
    document.add_heading("Validation Standard", level=2)
    document.add_paragraph(
        "Salus should keep verified facts separate from reported conditions, reasonable "
        "inferences, and unresolved unknowns. A written plan is not sufficient evidence by itself."
    )
    hypothesis = result.get("preliminary_hypothesis") or {}
    if hypothesis:
        document.add_heading("Preliminary Working Hypothesis and Level 1 Action", level=2)
        for key in ("reported_basis", "working_assumption", "level_1_action"):
            if hypothesis.get(key):
                document.add_paragraph(str(hypothesis[key]))
        _add_bullets(document, hypothesis.get("checklist") or ())

    document.add_page_break()
    document.add_heading("Recommended Protection Package", level=1)
    provisional_path = package.get("provisional_path") or {}
    if provisional_path:
        document.add_heading("Possible Level 1 Scope Band", level=2)
        document.add_paragraph(
            f"{provisional_path.get('label', 'To confirm')}. "
            f"{provisional_path.get('reason', '')} "
            f"{provisional_path.get('next_step', '')} "
            "This is a starting suggestion; Salus must confirm the scope and written fee."
        )
    receipt = package.get("scope_receipt") or {}
    if receipt:
        document.add_heading("Draft Scope and Preparation", level=2)
        document.add_paragraph(f"Receipt {receipt.get('receipt_id') or 'ID pending'} · {receipt.get('version', '')}")
        document.add_paragraph(str(receipt.get("lead_sentence", "")))
        for label, key in (("Requested operation", "requested_boundary"),
                           ("Requested location", "requested_location"),
                           ("Outside the proposed boundary", "outside_boundary"),
                           ("Price", "price_state"), ("Schedule", "schedule_state"),
                           ("Decision role", "decision_owner"),
                           ("Records coordinator", "records_coordinator"),
                           ("Next step", "next_step")):
            document.add_paragraph(f"{label}: {receipt.get(key, 'To confirm')}")
        document.add_paragraph("What to prepare:")
        _add_bullets(document, receipt.get("member_prepares") or ())
        document.add_paragraph(str(receipt.get("salus_deliverable", "")))
        if receipt.get("milestones"):
            document.add_paragraph("Five steps:")
            _add_bullets(document, (f"{item['step']} — {item['owner']}. {item['complete_when']}" for item in receipt["milestones"]))
        if receipt.get("choices"):
            document.add_paragraph("Your choices:")
            _add_bullets(document, (f"{item['choice']} — {item['effect']}" for item in receipt["choices"]))
        document.add_paragraph(str(receipt.get("status", "Draft for Salus review")))
    if primary:
        document.add_paragraph(
            f"The possible paid next step is {primary.get('title', 'Professional Review')}. "
            f"{primary.get('summary', '')}"
        )
        document.add_paragraph(f"Why start here: {primary.get('why', '')}")
    document.add_paragraph("Every new Protected Member first completes a qualified Level 1A integrated assessment for one named site or function. Part 2 may signal later Level 1B/C or Level 2/3 work, but those needs do not enlarge the first scope or permit direct entry. The first one-unit Level 1A Access assessment is fixed at $1,500 prepaid. Other Part 2 selections do not change its price; Salus discusses and quotes additional work with the Protected Member after the qualified integrated report.")
    sequence = package.get("sequence") or []
    document.add_heading("Recommended Sequence", level=1)
    sequence_rows = _sequence_rows(package)
    _add_table(document, ("Phase", "Service", "Purpose"), sequence_rows, widths=(.8, 2.7, 2.9))
    if package.get("later_phase_services"):
        document.add_heading("Other Services to Discuss After Salus Review", level=1)
        for service in package["later_phase_services"]:
            document.add_paragraph(
                f"{service.get('title', 'Service')} - separate quote if suitable. "
                f"{service.get('summary', '')}"
            )

    document.add_heading("Preliminary Scope for Salus Review", level=1)
    document.add_paragraph(
        "A Salus professional should confirm the Protected Member's objectives, operating "
        "environment, authority, evidence, facilities, dependencies, handling requirements, "
        "desired outcomes, schedule, and resource constraints before finalizing an engagement."
    )
    _add_bullets(document, (
        "Validate questionnaire responses and resolve material information gaps.",
        "Map essential functions to people, facilities, technology, utilities, suppliers, partners, and public services.",
        "Establish measurable capability targets and compare them with demonstrated current capability.",
        "Prioritize practical corrective actions, owners, dependencies, costs, and validation measures.",
        "Define training, exercise, assurance, reassessment, and continuing-improvement requirements.",
    ))
    document.add_page_break()
    document.add_heading("Four Functions, One Client Report", level=1)
    document.add_paragraph(
        "Each approved assessment produces one integrated SalCAPA™ client report for the same named boundary. "
        "Distinct SalINTEL™, SalTHIRA™, and SalOPS™ internal analytical records support its evidence, scenario analysis, operational choices, and decision. "
        "At Level 1 the conclusions are source-based with explicit unknowns; deeper work revises the integrated report."
    )
    _add_table(document, ("Function and role", "Contribution to the integrated report"), (
        (f"{name} — {role}", description) for name, role, description in _BOARD_REPORTS
    ), widths=(1.8, 4.6))
    document.add_heading("Assessment Depth: Levels 1, 2, and 3", level=1)
    document.add_paragraph(
        "The level describes the depth of evidence and validation. It is separate from the A, B, "
        "or C band, which describes the width of the named operating boundary. A qualified Level 1A comes first; wider Level 1B/C work follows separately. Each later level "
        "requires a qualified prior-level package and a new written scope."
    )
    _add_table(document, ("Depth", "Included work and decision value"), _ASSESSMENT_LEVELS, widths=(2.0, 4.4))
    document.add_heading("Assessment Scope: Bands A, B, and C", level=1)
    document.add_paragraph(
        "Band A covers one integrated site or function; B covers two named sites or materially "
        "different profiles; C covers a defined multi-site or cross-functional slice. The band "
        "does not raise or lower the depth of an assessment."
    )
    document.add_heading("Nine Assessment Paths", level=1)
    _add_table(document, ("Path", "Boundary and work included"), _ASSESSMENT_PATHS, widths=(1.15, 5.25))
    document.add_paragraph(
        "Every new Protected Member starts with the fixed $1,500 prepaid Level 1A Access offer for one named unit. "
        "It does not require per-order Salus approval when the order fits its stated boundary. "
        "Wider bands, deeper levels, and other services are considered with the Protected Member after the qualified Level 1A integrated report and require separate later scope, quote, and authorization."
    )
    document.add_heading("Board Investment Gate", level=1)
    _add_bullets(document, (
        "Authorize the first named Level 1A unit, decision owner, evidence access, exclusions, and spending limit.",
        "Require the integrated report to distinguish verified evidence, reported conditions, assumptions, and unknowns.",
        "Review the qualified Level 1A priorities and alternatives before authorizing Level 1B/C, Level 2 validation or Level 3 specialist work.",
        "Track approved actions, accountable owners, due dates, and proof of improvement.",
    ))

    document.add_heading("Human Review and Decision Points", level=1)
    document.add_paragraph(
        "The approved, bounded Level 1A Access offer may be purchased automatically at its fixed prepaid price "
        "for one named site or function after agreement acceptance and payment. Part 2 selections do not add priced work. Automated screening does not establish a final "
        "risk finding or authorize expanded work. A qualified Salus reviewer confirms assessment findings, "
        "other scopes, specialists, pricing, handling controls, and any protective decision."
    )
    document.add_heading("Recommended Immediate Actions", level=1)
    _add_table(document, ("Timing", "Action", "Responsible party"), (
        ("Now", "Assign an authorized Salus reviewer and confirm secure handling.", "Salus"),
        ("Before purchase", "Confirm one covered site or function, exclusions, and the $1,500 price with applicable tax before checkout.", "Decision owner"),
        ("Before paid work", "Accept the applicable written agreement and prepay the approved fee.", "Protected Member"),
        ("After agreement", "Request only the records needed for the agreed Level 1 boundary.", "Salus"),
        ("After assessment", "Review the integrated report, options and any separately proposed service.", "Salus and decision owner"),
    ), widths=(1.45, 3.35, 1.6))

    document.add_heading("Decision Required", level=1)
    document.add_paragraph(
        "The next decision is whether to authorize the first named Level 1A unit, exclusions and spending limit. "
        "The first one-unit Level 1A Access order can proceed automatically after agreement acceptance and prepayment; "
        "additional work is discussed and separately quoted after the qualified Level 1A integrated report. Level 1B/C and deeper investment await qualified prerequisite reports."
    )

    document.add_heading("Important Notice", level=1)
    document.add_paragraph(
        "This preliminary report is based on self-reported information and automated screening. "
        "It is not a certification or a legal, insurance, regulatory, engineering, medical, "
        "cybersecurity, or safety determination. Final conclusions require qualified Salus review."
    )

    document.add_heading("Appendix A Assessment Method", level=1)
    document.add_paragraph(
        "Protection Advisor maps its questions to a 32-capability framework across Prevention, "
        "Protection, Mitigation, Response, and Recovery. A short screen does not directly assess "
        "every capability; unasked topics remain unknown. Any scores organize professional review "
        "and do not establish risk, compliance, or readiness."
    )
    document.add_heading("Interpretation Rules", level=2)
    _add_table(document, ("Element", "How it should be interpreted"), (
        ("Mission area score", "Reported-need indicator; higher means more reported need, not measured readiness"),
        ("Need score", "A relative priority within this submission; not probability or consequence"),
        ("Reported need", "A condition that may require improvement or validation"),
        ("Information gap", "An unknown that could alter findings, priorities, scope, or recommendations"),
        ("Separate service", "An optional proposal with its own scope and authority; not a package-level label"),
    ), widths=(1.75, 4.65))
    document.add_heading("Quality and Evidence Principles", level=2)
    _add_bullets(document, (
        "Use current, relevant, traceable evidence and record its source, date, owner, and limitations.",
        "Test plans and controls under realistic stress, reduced staffing, degraded systems, and competing-resource conditions.",
        "Reassess when conditions, threats, facilities, leadership, dependencies, or evidence materially change.",
    ))

    document.add_heading("Appendix B Preliminary Service Rationale", level=1)
    document.add_paragraph(str(package.get("rationale") or "Service recommendations require Salus professional validation."))
    service_rows = []
    for service in package.get("services") or []:
        service_rows.append((service.get("title", "Service"), "Quote pending", service.get("why", "")))
    _add_table(document, ("Possible separate service", "Offer status", "Preliminary rationale"), service_rows, widths=(2.1, 1.0, 3.3))
    document.add_heading("Limitations", level=2)
    document.add_paragraph(
        "This report does not contain enough validated evidence to support final findings about "
        "specific facilities, personnel, threats, controls, compliance, costs, schedules, or "
        "operational effectiveness. Those matters must be developed during professional review."
    )


def _replace_text_across_runs(root, old: str, new: str) -> int:
    """Replace split Word text without rebuilding paragraphs or text boxes."""
    replacements = 0
    for paragraph in root.xpath(".//w:p"):
        nodes = paragraph.xpath(".//w:t")
        while nodes:
            combined = "".join(node.text or "" for node in nodes)
            start = combined.find(old)
            if start < 0:
                break
            end = start + len(old)
            offset = 0
            first_index = first_offset = last_index = last_offset = None
            for index, node in enumerate(nodes):
                node_text = node.text or ""
                next_offset = offset + len(node_text)
                if first_index is None and start < next_offset:
                    first_index = index
                    first_offset = start - offset
                if end <= next_offset:
                    last_index = index
                    last_offset = end - offset
                    break
                offset = next_offset
            if first_index is None or last_index is None:
                break
            first = nodes[first_index]
            last = nodes[last_index]
            prefix = (first.text or "")[:first_offset]
            suffix = (last.text or "")[last_offset:]
            first.text = prefix + new + (suffix if first_index == last_index else "")
            for index in range(first_index + 1, last_index):
                nodes[index].text = ""
            if first_index != last_index:
                last.text = suffix
            replacements += 1
    return replacements


def _trim_after_cover_page(document) -> None:
    """Keep the exact first-page cover and remove the template's old report body."""
    body = document.element.body
    page_break_seen = False
    for child in list(body):
        if child.tag.endswith("}sectPr"):
            continue
        if page_break_seen:
            body.remove(child)
            continue
        if child.xpath('.//w:br[@w:type="page"]') or child.xpath('.//w:pPr/w:sectPr'):
            page_break_seen = True
    if not page_break_seen:
        raise ValueError("template cover-page boundary was not found")


def _replace_story(target, source_xml, source_part) -> None:
    target.is_linked_to_previous = False
    element = target._element
    for child in list(element):
        element.remove(child)
    relationship_ids = {}
    for old_id, relationship in source_part.rels.items():
        if relationship.is_external:
            new_id = target.part.relate_to(
                relationship.target_ref,
                relationship.reltype,
                is_external=True,
            )
        else:
            new_id = target.part.relate_to(relationship.target_part, relationship.reltype)
        relationship_ids[old_id] = new_id
    for child in source_xml:
        copied = deepcopy(child)
        for descendant in copied.iter():
            for attribute, value in list(descendant.attrib.items()):
                if value in relationship_ids:
                    descendant.set(attribute, relationship_ids[value])
        element.append(copied)


def _clear_story(target) -> None:
    target.is_linked_to_previous = False
    element = target._element
    for child in list(element):
        element.remove(child)


def _normalize_footer(footer) -> None:
    from docx.oxml.ns import qn

    for node in footer._element.iter(qn("w:t")):
        if node.text and node.text.startswith("Page "):
            node.text = "page " + node.text[5:]
    for node in footer._element.iter(qn("w:rFonts")):
        for attribute in ("ascii", "hAnsi", "cs"):
            node.set(qn(f"w:{attribute}"), "Times New Roman")



def _describe_report_graphics(document) -> None:
    """Make the approved template's cover shapes and copied logo accessible."""
    from docx.oxml.ns import qn

    found = set()
    for graphic in document.element.iter(qn("wp:docPr")):
        text = " ".join("".join(graphic.getparent().itertext()).split()).lower()
        if "client" in text and "report reference" in text:
            key, description = "identity", "Report identification: client, project, reference, and issue date."
        elif "do not look" in text and "authorized" in text:
            key, description = "warning", "Authorization warning: do not read this report unless authorized."
        elif "report handling notice" in text:
            key, description = "handling", "Report handling notice describing confidential preliminary use and distribution."
        else:
            raise ValueError("unrecognized template cover graphic requires accessibility review")
        graphic.set("descr", description)
        found.add(key)
    if found != {"identity", "warning", "handling"}:
        raise ValueError("approved template cover graphics are missing")

    for section in document.sections:
        for graphic in section.footer._element.iter(qn("wp:docPr")):
            if graphic.get("name") != "Picture 1":
                raise ValueError("unrecognized template footer graphic requires accessibility review")
            graphic.set("descr", "Salus Solutions logo.")


def _apply_report_handling(document, requested_handling: str) -> None:
    """Adapt the approved Salus cover without asserting an unverified CUI designation."""
    display = "CUI review requested" if requested_handling == "CUI" else requested_handling
    watermark = "REVIEW" if requested_handling == "CUI" else requested_handling.upper()
    notice = (
        f"Requested handling: {display}. Salus must validate applicable distribution, "
        "records, and government information controls before formal release. "
        "Distribute this preliminary report only to authorized recipients."
    )
    substitutions = (
        ("CONFIDENTIALITY NOTICE and Controlled Unclassified Information (CUI):", "REPORT HANDLING NOTICE"),
        (
            "The contents of this document include information the Government or related entities",
            "This preliminary Salus report is prepared for the recipient identified on the cover. "
            "It describes self-reported conditions and is subject to professional review.",
        ),
        (
            "The contents of this document or email, including attachments, may also contain information that is CUI.",
            notice,
        ),
    )
    for paragraph in document.element.body.xpath(".//w:p"):
        nodes = paragraph.xpath(".//w:t")
        combined = "".join(node.text or "" for node in nodes)
        for prefix, replacement in substitutions:
            if combined.startswith(prefix) and nodes:
                nodes[0].text = replacement
                for node in nodes[1:]:
                    node.text = ""
                break

    for paragraph in document.sections[0].header._element.xpath(".//w:p"):
        nodes = paragraph.xpath(".//w:t")
        combined = "".join(node.text or "" for node in nodes)
        if "Controlled Unclassified Information (CUI)" in combined and nodes:
            nodes[0].text = f"---SALUS SOLUTIONS | PROTECTION ADVISOR | {display.upper()}---"
            for node in nodes[1:]:
                node.text = ""
    for element in document.sections[0].header._element.iter():
        if element.tag.endswith("}textpath") and element.get("string") == "CONFIDENTIAL":
            element.set("string", watermark)


def render_protection_advisor_docx(
    *,
    template_path: str | os.PathLike[str],
    output_path: str | os.PathLike[str],
    context: ProtectionAdvisorReportContext,
    part1_text: str,
    part2_text: str,
) -> Path:
    """Render a nonbinding, review-gated Protection Advisor report.

    The renderer writes a new DOCX and never overwrites the source template.
    It does not release a report, create a contract, or approve a CUI marking.
    """
    if not part1_text.strip() or not part2_text.strip():
        raise ValueError("both Part 1 and Part 2 report content are required")
    source = Path(template_path)
    destination = Path(output_path)
    if not source.is_file():
        raise FileNotFoundError(f"Protection Advisor template not found: {source}")
    if source.resolve() == destination.resolve():
        raise ValueError("output must not overwrite the report template")

    try:
        from docx import Document
        from docx.enum.section import WD_SECTION
    except ImportError as exc:
        raise RuntimeError("python-docx is required for DOCX Protection Advisor reports") from exc

    document = Document(str(source))
    document.core_properties.title = "Protection Advisor Scope and Readiness Report"
    fields = context.as_template_fields()
    substitutions = {
        "Protection Advisor AssessmentTM": "Protection Advisor Scope and Readiness Report",
        "(place client code name here)": fields["ClientCodeName"],
        "(place project code name here)": fields["ProjectCodeName"],
        "(place date and time here)": fields["GeneratedAt"],
        "(day, month, year, time)": fields["GeneratedAt"],
        "(place system-generated immutable reference here)": fields["ReportReference"],
    }
    marker_found = any(_INSERT_MARKER in paragraph.text for paragraph in document.paragraphs)
    replacement_count = sum(
        _replace_text_across_runs(document.element.body, old, new)
        for old, new in substitutions.items()
    )
    if replacement_count < 4:
        raise ValueError("template identity fields were not found")
    if not marker_found:
        raise ValueError("template Part 1/Part 2 insertion marker was not found")

    _trim_after_cover_page(document)

    _apply_report_handling(document, fields["InformationClassificationHandling"])

    cover_section = document.sections[0]
    # Capture the source story parts before creating any new section. Accessing a
    # new section's linked header/footer can change which part python-docx
    # resolves for earlier sections; retaining these handles preserves embedded
    # image relationships when the template footer is copied.
    cover_header_part = cover_section.header.part
    cover_footer_part = cover_section.footer.part
    cover_header = deepcopy(cover_section.header._element)
    cover_footer = deepcopy(cover_section.footer._element)

    blank_section = document.add_section(WD_SECTION.CONTINUOUS)
    # The second page is intentionally empty, including its header and footer.
    _clear_story(blank_section.header)
    _clear_story(blank_section.footer)

    results_section = document.add_section(WD_SECTION.NEW_PAGE)
    from docx.shared import Inches
    results_section.bottom_margin = Inches(1.15)
    _replace_story(results_section.header, cover_header, cover_header_part)
    from docx.shared import Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    marking = results_section.header.add_paragraph()
    marking.alignment = WD_ALIGN_PARAGRAPH.CENTER
    marking.paragraph_format.space_before = Pt(0)
    marking.paragraph_format.space_after = Pt(0)
    run = marking.add_run("CONFIDENTIAL — SALUS PROTECTED INFORMATION")
    run.font.name = "Arial"
    run.font.size = Pt(7.5)
    run.font.color.rgb = RGBColor.from_string("7A1F1F")
    _replace_story(results_section.footer, cover_footer, cover_footer_part)
    _normalize_footer(cover_section.footer)
    _normalize_footer(results_section.footer)

    try:
        result = json.loads(part1_text)
        package = json.loads(part2_text)
    except (TypeError, json.JSONDecodeError):
        # Preserve the original renderer contract for controlled callers that
        # supply already-written narrative instead of model JSON. The text is
        # placed inside the professional architecture, never emitted as a raw
        # questionnaire or serialized export.
        result = {
            "recommendation": "Professional review recommended",
            "strength_count": 0,
            "attention_count": 1,
            "information_gap_count": 0,
            "core_capabilities_considered": 32,
            "mission_area_scores": {},
            "priority_capabilities": [],
            "attention_topics": [part1_text.strip()],
            "information_gaps": [],
        }
        package = {
            "primary_service": {
                "title": "Protection Advisor Professional Review",
                "level": 1,
                "level_name": "Level 1",
                "summary": part2_text.strip(),
                "why": "The supplied preliminary narrative requires authorized Salus validation.",
            },
            "sequence": ["Protection Advisor Professional Review"],
            "later_phase_services": [],
            "services": [],
            "rationale": part2_text.strip(),
        }
    if not isinstance(result, dict) or not isinstance(package, dict):
        raise ValueError("Protection Advisor report content must be structured objects")
    _professional_body(document, fields, result, package)

    # Section creation can resolve the cover to a different footer part. Apply
    # the required phrase and body font to both final parts just before saving.
    _normalize_footer(document.sections[0].footer)
    _normalize_footer(document.sections[-1].footer)
    _describe_report_graphics(document)

    destination.parent.mkdir(parents=True, exist_ok=True)
    from salus_document_styles import apply_heading_spacing
    apply_heading_spacing(document)
    document.save(str(destination))
    return destination



def _export_generated_report(output_path, build, *, receipt=False):
    """Export only the in-process template result. No uploaded documents."""
    import shutil
    import subprocess
    import tempfile
    import zipfile
    from defusedxml.ElementTree import fromstring
    from pypdf import PdfReader

    target = Path(output_path)
    if not report_fonts_available():
        raise RuntimeError("Required embedded report font is missing: Arial or Times New Roman")
    target.parent.mkdir(parents=True, exist_ok=True)
    office = Path(r"C:\Program Files\LibreOffice\program\soffice.com" if os.name == "nt" else "/usr/bin/soffice")
    if not office.is_file():
        raise RuntimeError("Approved LibreOffice installation missing")
    with tempfile.TemporaryDirectory(prefix="salus-export-") as folder:
        root = Path(folder).resolve()
        doc = root / "report.docx"
        build(doc)
        with zipfile.ZipFile(doc) as archive:
            for name in archive.namelist():
                if name.lower().endswith((".bin", ".vba")) or "/embeddings/" in name.lower():
                    raise ValueError("Active report content denied")
                if name.endswith(".rels") and any(r.get("TargetMode", "").lower() == "external"
                                                  for r in fromstring(archive.read(name))):
                    raise ValueError("External report reference denied")
        profile = root / "profile"
        (profile / "user").mkdir(parents=True)
        (profile / "user/registrymodifications.xcu").write_text(
            '<oor:items xmlns:oor="http://openoffice.org/2001/registry">'
            '<item oor:path="/org.openoffice.Office.Common/Security/Scripting">'
            '<prop oor:name="MacroSecurityLevel" oor:op="fuse"><value>3</value></prop>'
            '</item></oor:items>', encoding="utf-8")
        env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "ProgramFiles", "ProgramFiles(x86)", "LANG") if k in os.environ}
        env.update(HOME=str(root), TMPDIR=str(root), TEMP=str(root), TMP=str(root),
                   PATH=str(office.parent) + os.pathsep + os.defpath, SAL_USE_VCLPLUGIN="svp")
        subprocess.run([str(office), "-env:UserInstallation=" + profile.as_uri(),
                        "--headless", "--nologo", "--norestore", "--nodefault",
                        "--nofirststartwizard", "--convert-to", "pdf:writer_pdf_Export",
                        "--outdir", str(root), str(doc)], cwd=root, env=env,
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=True, timeout=60)
        pdf = root / "report.pdf"
        with pdf.open("rb") as stream:
            pages = PdfReader(stream, strict=True).pages
            if receipt:
                if len(pages) != 1 or not pages[0].extract_text().strip():
                    target.unlink(missing_ok=True)
                    raise RuntimeError("Scope receipt exceeds one page or is blank")
            elif len(pages) < 3 or pages[1].extract_text().strip() or not pages[2].extract_text().strip():
                raise ValueError("Invalid report cover, blank page or body")
        with target.open("xb") as result, pdf.open("rb") as stream:
            shutil.copyfileobj(stream, result)
    return target


def render_protection_advisor_pdf(
    *,
    output_path: str | os.PathLike[str],
    context: ProtectionAdvisorReportContext,
    result: dict,
    package: dict,
) -> Path:
    import json
    return _export_generated_report(output_path, lambda path: render_protection_advisor_docx(
        template_path=Path(__file__).with_name("Protection Advisor Report Template.docx"),
        output_path=path, context=context, part1_text=json.dumps(result, ensure_ascii=False),
        part2_text=json.dumps(package, ensure_ascii=False)))


def report_fonts_available() -> bool:
    """Whether the approved PDF fonts are available to the local renderer."""
    font_dir = Path(os.environ.get(
        "SALUS_REPORT_FONT_DIR",
        r"C:\Windows\Fonts" if os.name == "nt" else "/usr/share/fonts/truetype/msttcorefonts",
    ))
    return all((font_dir / name).is_file() for name in ("times.ttf", "arial.ttf", "arialbd.ttf"))


def render_scope_receipt_docx(
    *,
    output_path: str | os.PathLike[str],
    context: ProtectionAdvisorReportContext,
    receipt: dict,
) -> Path:
    """Create the approved-font one-page receipt for governed M365 conversion."""
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches, Pt

    fields = context.as_template_fields()
    document = Document()
    document.core_properties.title = "Salus Solutions | Confidential scope receipt"
    section = document.sections[0]
    section.top_margin = Inches(.52)
    section.bottom_margin = Inches(.55)
    section.left_margin = Inches(.75)
    section.right_margin = Inches(.75)
    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)
    normal.paragraph_format.space_after = Pt(3)

    def add(text: object, *, heading: bool = False) -> None:
        p = document.add_paragraph()
        p.paragraph_format.space_after = Pt(4 if heading else 3)
        run = p.add_run(str(text or ""))
        run.font.name = "Arial" if heading else "Times New Roman"
        run.bold = heading
        run.font.size = Pt(11 if heading else 10)

    def table(rows: list[tuple[str, str]]) -> None:
        result = document.add_table(rows=0, cols=2)
        result.style = "Table Grid"
        for left, right in rows:
            cells = result.add_row().cells
            for cell, value in zip(cells, (left, right)):
                cell.text = str(value or "")
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.name = "Times New Roman"
                        run.font.size = Pt(9)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title.add_run("Salus Solutions | Confidential scope receipt")
    title_run.font.name = "Arial"
    title_run.font.size = Pt(14)
    title_run.bold = True
    add(f"{receipt.get('receipt_id') or 'Draft ID pending'} | {receipt.get('version') or 'Version pending'} | {fields['GeneratedAt']}")
    add(f"Protected Member: {fields['ClientCodeName']} | Project: {fields['ProjectCodeName']}")
    add(receipt.get("lead_sentence"))
    table([
        ("Covered", str(receipt.get("requested_boundary") or "To confirm") + " at " + str(receipt.get("requested_location") or "location to confirm")),
        ("Outside scope", str(receipt.get("outside_boundary") or "To confirm")),
        ("Possible path", str(receipt.get("possible_path") or "To confirm")),
        ("What you receive", str(receipt.get("salus_deliverable") or "To confirm")),
        ("Price", str(receipt.get("price_state") or "Written quote pending")),
        ("Schedule", str(receipt.get("schedule_state") or "Dates to confirm in writing")),
        ("Decision role", str(receipt.get("decision_owner") or "To confirm")),
        ("Records coordinator", str(receipt.get("records_coordinator") or "To confirm")),
    ])
    add("What to prepare", heading=True)
    for item in receipt.get("member_prepares") or ():
        add("• " + str(item))
    add("Five steps", heading=True)
    table([
        (f"{index}. {item.get('step', '')} — {item.get('owner', '')}", str(item.get("complete_when", "")))
        for index, item in enumerate(receipt.get("milestones") or (), 1)
    ])
    add("Your choices", heading=True)
    table([
        (str(item.get("choice", "")), str(item.get("effect", "")))
        for item in receipt.get("choices") or ()
    ])
    add(receipt.get("status") or "Draft for Salus review")
    add("This receipt is a preparation aid, not a contract, completed assessment, fixed quote or authorization to begin paid work. Salus confirms the boundary, eligibility and written fee before an agreement.")
    footer = section.footer.paragraphs[0]
    footer.text = "Salus Solutions | Confidential                                      page 1 of 1"
    for run in footer.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(8)
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    from salus_document_styles import apply_heading_spacing
    apply_heading_spacing(document)
    document.save(str(destination))
    return destination


def render_scope_receipt_pdf(
    *,
    output_path: str | os.PathLike[str],
    context: ProtectionAdvisorReportContext,
    receipt: dict,
) -> Path:
    return _export_generated_report(output_path, lambda path: render_scope_receipt_docx(
        output_path=path, context=context, receipt=receipt), receipt=True)
