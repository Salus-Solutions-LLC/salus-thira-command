#!/usr/bin/env python3
"""Focused acceptance for the public Protection Advisor."""
from __future__ import annotations

import importlib
import json
import os
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

with tempfile.TemporaryDirectory() as td:
    db_path=str(Path(td)/"advisor.db")
    os.environ.update({
        "SALUS_DB_BACKEND":"sqlite",
        "SALUS_DB_PATH":db_path,
        "SALUS_ENV":"development",
        "SALUS_AUTH_MODE":"prototype",
        "SALUS_COOKIE_SECURE":"0",
        "SALUS_RATE_LIMIT_ENABLED":"1",
        "SALUS_RATE_LIMIT_REQUESTS":"500",
        "SALUS_ADVISOR_NOTIFICATION_MODE":"outbox",
        "SALUS_ADVISOR_NOTIFICATION_FROM":"protectionadvisor@salus.solutions",
        "SALUS_ADVISOR_NOTIFICATION_TO":"mduncan@salus.solutions",
    })
    app_module=importlib.import_module("app")
    from fastapi.testclient import TestClient
    from public_protection_advisor import (
        ACCESS_SCOPE_NOTICE_VERSION, CORE_CAPABILITIES, COVERED_OPERATION_TAGS,
        NOTIFICATION_FROM, PRIMARY_OUTCOME_OPTIONS, QUESTION_BLUEPRINTS,
        QUESTIONNAIRE_VERSION, SubmitCommand, _package_recommendation,
        _page, _questions, _review_detail, _review_page, _verification_page,
    )
    from salus_package_path import draft_level_1_scope_receipt

    assert NOTIFICATION_FROM=="protectionadvisor@salus.solutions"
    acceptance_script=(ROOT/"tools/live_public_protection_advisor_acceptance.sh").read_text(encoding="utf-8")
    assert f'.questionnaire_version=="{QUESTIONNAIRE_VERSION}"' in acceptance_script
    assert f'questionnaire_version:"{QUESTIONNAIRE_VERSION}"' in acceptance_script
    assert acceptance_script.count(QUESTIONNAIRE_VERSION)==2, "live acceptance must match the current questionnaire"
    assert f'access_scope_notice_version:"{ACCESS_SCOPE_NOTICE_VERSION}"' in acceptance_script
    assert "access_scope_acknowledged:true" in acceptance_script
    assert "Independent assessment and priorities" in PRIMARY_OUTCOME_OPTIONS
    assert acceptance_script.count('primary_objective:"Independent assessment and priorities"')==2
    assert len(COVERED_OPERATION_TAGS)==14
    assert "House of Worship" in COVERED_OPERATION_TAGS
    assert SubmitCommand.model_fields["primary_objective"].is_required()
    assert not SubmitCommand.model_fields["investment_range"].is_required()
    assert not SubmitCommand.model_fields["decision_authority"].is_required()
    assert not SubmitCommand.model_fields["records_coordinator_role"].is_required()
    role_unknown=draft_level_1_scope_receipt({}, {"band":"", "label":"Level 1 band to confirm"})
    assert role_unknown["version"]=="SPA-SCOPE-RECEIPT-0.6.0"
    assert "Assign a decision role" in role_unknown["decision_owner"]
    assert "Assign a records coordinator" in role_unknown["records_coordinator"]
    assert len(CORE_CAPABILITIES)==32
    assert {cap for row in QUESTION_BLUEPRINTS for cap in row[3]}==set(CORE_CAPABILITIES)
    assert set(area for areas in CORE_CAPABILITIES.values() for area in areas)=={
        "Prevention","Protection","Mitigation","Response","Recovery"
    }

    client=TestClient(app_module.app)
    canonical=client.get("/protection-advisor",follow_redirects=False)
    assert canonical.status_code==307
    assert canonical.headers["location"]=="https://www.salus.solutions/protection-advisor"
    assert canonical.headers["cache-control"]=="no-store"
    page=client.get("/protection-advisor/embed")
    assert page.status_code==200
    assert "Protection Advisor" in page.text
    assert "Anonymous Protection Readiness Review" in page.text
    assert "Understand the scope and readiness profile" in page.text
    assert "Child care or early education" in page.text
    assert "Agriculture, ranching or animal care" in page.text
    assert "Potential investment range (optional)" in page.text
    assert "19 shared readiness questions" in page.text
    assert "answer from my current knowledge without guessing" in page.text
    assert "Return to Your Part 2 Profile" in page.text
    assert 'id="deleteAnonymousRecord"' in page.text
    assert 'onclick="deleteAnonymousRecord()"' in page.text
    assert 'window.confirm("Permanently delete this anonymous Protection Advisor record' in page.text
    assert 'onchange="saveAnswer(this.name,this.value)"' in page.text
    assert 'id="questionProgress"' in page.text
    assert 'id="previousQuestion"' in page.text
    assert 'id="nextQuestion"' in page.text
    assert 'id="reviewResults"' in page.text
    assert 'questions.map((q,i)=>' not in page.text
    assert 'const q=questions[questionIndex]' in page.text
    assert 'class="question-nav"' in page.text
    assert ".question-nav{position:sticky;bottom:0" in page.text
    assert '<aside class="assessment-important"><strong>Important notice:</strong>' in page.text
    assert 'document.getElementById("assessment").scrollIntoView' in page.text
    assert "saveAnswer(''+q.key+'',''+s+'')" not in page.text
    assert "Other services to discuss after Salus review" in page.text
    shell_html=_page()
    assert "/static/salus-reticle.svg" in shell_html
    assert '<header class="salus-header">' in shell_html
    assert "font-size:56px" in shell_html
    assert "font-size:32px" in shell_html
    assert "font-size:28px" in shell_html
    assert 'aria-current="page">Protection Advisor' in shell_html
    for label, href in (
        ("Industries", "https://www.salus.solutions/industries"),
        ("Discovery Library", "https://www.salus.solutions/discoverylibrary-old"),
        ("Payments", "https://www.salus.solutions/payments"),
        ("Protected Member Login", "https://salcapa.salus.solutions/"),
    ):
        assert f'<a href="{href}">{label}</a>' in shell_html

    embedded=client.get("/protection-advisor/embed")
    assert embedded.status_code==200
    assert 'class="review-site-nav" hidden' in embedded.text
    assert 'aria-label="Salus website home (opens in a new tab)"' in embedded.text
    assert 'window.self===window.top' in embedded.text
    assert 'Begin anonymous review</button>' in embedded.text
    assert 'class="error" role="alert"' in embedded.text
    assert ' &gt;</button>' not in embedded.text and ' &gt;</a>' not in shell_html
    assert 'This free review does not start an order.' in embedded.text
    assert 'SalTHIRA™</a>' in shell_html and 'SalOPS™</a>' in shell_html
    for surface in (shell_html, embedded.text):
        example = surface.split('id="privateDecisionCheck">', 1)[1].split('<label for="orgType">', 1)[0]
        assert 'what decision are you facing?' in example
        assert example.count('<summary>') == 4
        assert 'collect no answers' in example and 'You can stop here' in example
        follow_up = surface.split('id="decisionAfterReview">', 1)[1].split('</details>', 1)[0]
        assert 'Keep names, contact lists' in follow_up
        for term in ('<input', '<form', '<script', '<button', '<select', 'href=', 'onclick=', 'data-', 'src=', 'fetch('):
            assert term not in example + follow_up
        assert 'Do not place another order' in surface
        assert 'separate from the Wix intake' in surface
        assert 'use your existing Wix intake and leave this box unchecked' in surface
    assert '<input type="checkbox" name="operationTag" value="House of Worship"> House of Worship' in embedded.text
    assert "Primary outcomes sought (choose any that apply)" in embedded.text
    assert 'id="accessScopeGuide"' in embedded.text
    assert 'id="accessScopeAcknowledged"' in embedded.text
    assert "Required first assessment for the separate Level 1A Access path" in embedded.text
    assert "This separate profile begins with one Level 1A Access assessment." in embedded.text
    assert "The Level 1A Assessment on Wix costs $1,495" in embedded.text
    assert "It does not apply to Wix orders." in embedded.text
    part2 = embedded.text.split("These candid questions", 1)[1].split('id="accessScopeAcknowledged"', 1)[0]
    assert "on Wix costs $1,495" in part2 and "do not order again" in part2
    assert "every customer must first complete the $1,500" not in embedded.text
    assert "this separate Access agreement covers the $1,500" in embedded.text
    assert "$1,500" not in embedded.text.split('<section id="profileAgreement"', 1)[0]
    assert "$1,500" not in embedded.text.split("function updateAccessScopeGuide()", 1)[1]
    assert "Several facilities — additional sites are later work" in embedded.text
    assert "Two named sites or operations — second unit is later work" in embedded.text
    assert "Training delivery and exercises are later work." in embedded.text
    assert "Selection records a need; it does not add work" in embedded.text
    assert "access_scope_notice_version:\"SPA-LEVEL1A-ACCESS-BOUNDARY-1.1.0\"" in embedded.text
    assert embedded.text.count('name="primaryObjective" value=')==10
    assert "function selectedPrimaryObjectives()" in embedded.text
    assert 'primary_objective:selectedPrimaryObjectives().join("; ")' in embedded.text
    assert "primary_objective:primaryObjective.value" not in embedded.text
    assert '<header class="salus-header">' not in embedded.text
    assert '<h1>Protection Advisor™</h1>' not in embedded.text
    assert '<h1 class="visually-hidden">Protection Advisor</h1>' in embedded.text
    assert "main{padding-top:8px;padding-bottom:18px}" in embedded.text
    assert "salus-protection-advisor-height" in embedded.text
    assert "preferred_min_height:900" in embedded.text
    assert "Print or Save Preliminary Summary" in embedded.text
    assert "Download Scope and Readiness Report" in embedded.text
    assert 'onclick="printAdvisor(&quot;part1&quot;)"' in embedded.text
    assert embedded.text.count('onclick="printAdvisor(&quot;part2&quot;)"') == 2
    assert embedded.text.count("Download Scope and Readiness Report") == 2
    assert '"/public/protection-advisor/scope-receipt.pdf":"/public/protection-advisor/report.pdf"' in embedded.text
    assert "Download provisional one-page scope summary" in embedded.text
    assert 'id="scopeReceiptStatus" class="muted" role="status" aria-live="polite"' in embedded.text
    assert 'getElementById(isReceipt?"scopeReceiptStatus":"detailedReportStatus")' in embedded.text
    assert 'credentials:"same-origin"' in embedded.text
    assert 'headers:{"X-CSRF-Token":csrf}' in embedded.text
    assert "response.blob()" in embedded.text
    assert "URL.createObjectURL(blob)" in embedded.text
    assert "link.download=filename" in embedded.text
    assert 'window.location.assign("/public/protection-advisor/report.pdf")' not in embedded.text
    assert 'id="relationshipWorkspace"' in embedded.text
    assert "Your Protection Advisor records" in embedded.text
    assert "Start New Record" in embedded.text
    assert 'fetch("/public/protection-advisor/assessments"' not in embedded.text
    assert 'call("/public/protection-advisor/assessments"' in embedded.text
    assert 'call("/public/protection-advisor/assessments/select"' in embedded.text
    assert "onclick=\"printAdvisor('part1')\"" not in embedded.text
    assert "onclick=\"printAdvisor('part2')\"" not in embedded.text
    assert "print-part1" in embedded.text and "print-part2" in embedded.text
    assert "CONFIDENTIAL" in embedded.text
    assert "Protected Member Code Name" in embedded.text
    assert "Requested report-handling profile" in embedded.text
    # These rendered IDs must match the Part 2 draft and submission readers.
    assert 'id="protectedMemberCode"' in embedded.text
    assert 'id="projectCode"' in embedded.text
    assert 'id="protectedMemberCodeName"' not in embedded.text
    assert 'id="projectCodeName"' not in embedded.text
    assert 'id="reportIdentityEditor"' in embedded.text
    assert "Edit code names and report handling" in embedded.text
    assert "Update report code names or requested handling" in embedded.text
    assert "SPA-REPORT-TEMPLATE-1.5.0" in embedded.text
    assert 'id="recordsCoordinatorRole"' in embedded.text
    assert "Who can coordinate authorized records and access?" in embedded.text
    assert "CONFIDENTIAL — SALUS PROTECTED INFORMATION" in embedded.text
    assert 'href="https://salcapa.salus.solutions/protection-advisor/services" target="_blank" rel="noopener noreferrer"' in embedded.text
    assert "frame-ancestors https://www.salus.solutions https://salus.solutions" in embedded.headers["content-security-policy"]
    assert "x-frame-options" not in embedded.headers

    catalog=client.get("/protection-advisor/services")
    assert catalog.status_code==200
    from public_protection_advisor import SERVICE_CATALOG
    assert "SalTHIRA™ risk assessment" in catalog.text and "six-step process" in catalog.text
    assert "SalINTEL™ protective intelligence" in catalog.text
    assert "SalOPS™ training and exercises" in catalog.text
    assert "SalCAPA™ program support" in catalog.text
    assert catalog.text.count('<article class="service">') == len(SERVICE_CATALOG)
    assert any(row[:2] == ("salthira", "Salus THIRA Assessment") for row in SERVICE_CATALOG)
    assert "Business Continuity and Recovery" in catalog.text
    assert '<header class="salus-header">' in catalog.text
    assert "font-size:56px" in catalog.text

    verification_html=_verification_page()
    assert '<header class="salus-header">' in verification_html
    assert "<h1>Email verified</h1>" in verification_html
    assert "retained assessment result does not expire" in verification_html

    refused=client.post("/public/protection-advisor/session",json={
        "organization_type":"Business",
        "primary_consent":False,
        "secondary_deidentified_consent":False,
    })
    assert refused.status_code==400

    started=client.post("/public/protection-advisor/session",json={
        "organization_type":"Faith-Based Organization",
        "primary_consent":True,
        "secondary_deidentified_consent":False,
    })
    assert started.status_code==200,started.text
    payload=started.json()
    csrf=payload["csrf_token"]
    headers={"X-CSRF-Token":csrf}
    questions=payload["questions"]
    assert payload["questionnaire_version"]=="SPA-PUBLIC-QUESTIONNAIRE-2.4.0"
    assert len(questions)==9
    assert all(q["key"] not in {"volunteer_roles","public_access"} for q in questions)
    assert all(q["capabilities"] and q["mission_areas"] and q["services"] for q in questions)

    for index,q in enumerate(questions):
        state="No" if index<4 else ("Unknown" if index==4 else "Validated")
        saved=client.post("/public/protection-advisor/answer",headers=headers,json={
            "question_key":q["key"],"answer_state":state,"note":""
        })
        assert saved.status_code==200,(q,saved.text)

    preliminary=client.post("/public/protection-advisor/preliminary",headers=headers,json={})
    assert preliminary.status_code==200,preliminary.text
    preliminary_result=preliminary.json()["result"]
    assert "on Wix costs $1,495" in preliminary_result["notice"] and "$1,500" not in preliminary_result["notice"]
    assert preliminary_result["attention_count"]==4
    assert preliminary_result["information_gap_count"]==1
    assert preliminary_result["core_capabilities_considered"]==32
    assert set(preliminary_result["mission_area_scores"])=={
        "Prevention","Protection","Mitigation","Response","Recovery"
    }
    assert all(value is None for value in preliminary_result["mission_area_scores"].values())
    first_part2_only=next(row for row in QUESTION_BLUEPRINTS if row[0] not in {q["key"] for q in questions})
    premature=client.post("/public/protection-advisor/answer",headers=headers,json={
        "question_key":first_part2_only[0],"answer_state":"No","note":""
    })
    assert premature.status_code==400

    no_account=client.post("/public/protection-advisor/submit",headers=headers,json={
        "protected_member_code_name":"Blocked Member","project_code_name":"Blocked Project",
        "handling_profile":"Commercial Confidential",
        "organization_name":"Blocked","contact_name":"Blocked","contact_email":"contact@example.com",
        "detailed_assessment_acknowledged":True,"identifiable_retention_consent":True,"access_scope_acknowledged":True,"access_scope_notice_version":"SPA-LEVEL1A-ACCESS-BOUNDARY-1.1.0",
        "facility_scope":"One facility","facility_locations":"Texas","personnel_range":"26–100",
        "affected_population_range":"101–500","annual_revenue_range":"$5 million–$25 million",
        "specific_activities":[],"essential_functions":"Services",
        "maximum_tolerable_downtime":"1–3 days",
        "existing_program_maturity":"Mostly informal",
        "internal_implementation_capacity":"Limited internal capacity",
        "primary_objective":"Independent assessment and priorities",
        "external_requirements":"Future planning or budget decision",
        "recent_concerns":"","desired_timing":"Within 90 days",
        "decision_authority":"Executive leadership","investment_range":"Need phased options",
    })
    assert no_account.status_code==401

    created=client.post("/public/protection-advisor/account",headers=headers,json={
        "email":"contact@example.com",
        "password":"Correct-Horse-Battery-2026",
        "detailed_assessment_acknowledged":True,
        "identifiable_retention_consent":True,
    })
    assert created.status_code==200,created.text
    assert created.json()["authenticated"] is True
    assert len(created.json()["questions"])==30  # 28 common and two faith/public additions
    assert len(created.json()["answers"])==len(questions)
    assert sum(q["part2_new"] for q in created.json()["questions"])==21
    assert all(not q["part2_new"] for q in created.json()["questions"] if q["key"] in {row["key"] for row in questions})
    assert {cap for q in created.json()["questions"] for cap in q["capabilities"]}==set(CORE_CAPABILITIES)

    draft=client.post("/public/protection-advisor/draft",headers=headers,json={
        "fields":{"protected_member_code_name":"Blue Lantern","project_code_name":"Steady Harbor",
                  "handling_profile":"Federal CUI","handling_authority":"Federal contract clause",
                  "designating_agency":"Example Federal Agency","contract_reference":"TASK-TEST-001",
                  "dissemination_controls":"Authorized recipients only",
                  "organization_name":"Public Pilot Organization","personnel_range":"101–500",
                  "records_coordinator_role":"Operations manager",
                  "covered_operation_tags":["Manufacturing or industrial work","Warehouse or distribution"]}
    })
    assert draft.status_code==200,draft.text

    logged_out=client.post("/public/protection-advisor/logout",headers=headers,json={})
    assert logged_out.status_code==200
    resumed=client.post("/public/protection-advisor/login",json={
        "email":"contact@example.com","password":"Correct-Horse-Battery-2026"
    })
    assert resumed.status_code==200,resumed.text
    resumed_payload=resumed.json()
    assert resumed_payload["draft"]["organization_name"]=="Public Pilot Organization"
    assert resumed_payload["draft"]["protected_member_code_name"]=="Blue Lantern"
    assert resumed_payload["draft"]["project_code_name"]=="Steady Harbor"
    assert resumed_payload["draft"]["records_coordinator_role"]=="Operations manager"
    assert resumed_payload["draft"]["covered_operation_tags"]==[
        "Manufacturing or industrial work","Warehouse or distribution"]
    headers={"X-CSRF-Token":resumed_payload["csrf_token"]}
    assert len(resumed_payload["questions"])==30
    assert len(resumed_payload["answers"])==len(questions)
    for q in resumed_payload["questions"]:
        if q["key"] in resumed_payload["answers"]:
            continue
        saved=client.post("/public/protection-advisor/answer",headers=headers,json={
            "question_key":q["key"],"answer_state":"Unknown","note":""
        })
        assert saved.status_code==200,(q,saved.text)

    submission_payload={
        "protected_member_code_name":"Blue Lantern",
        "project_code_name":"Steady Harbor",
        "handling_profile":"Federal CUI",
        "handling_authority":"Federal contract clause",
        "designating_agency":"Example Federal Agency",
        "contract_reference":"TASK-TEST-001",
        "dissemination_controls":"Authorized recipients only",
        "organization_name":"Public Pilot Organization",
        "contact_name":"Assessment Contact",
        "contact_email":"contact@example.com",
        "detailed_assessment_acknowledged":True,
        "identifiable_retention_consent":True,"access_scope_acknowledged":True,"access_scope_notice_version":"SPA-LEVEL1A-ACCESS-BOUNDARY-1.1.0",
        "facility_scope":"Several facilities",
        "covered_operation":"Two named manufacturing and fulfillment sites",
        "decision_units":"Two",
        "separate_findings":"Yes",
        "group_priorities":"No",
        "facility_locations":"Central Texas\nHill Country",
        "personnel_range":"101–500",
        "affected_population_range":"501–2,500",
        "annual_revenue_range":"$25 million–$100 million",
        "covered_operation_tags":["Manufacturing or industrial work","Warehouse or distribution"],
        "specific_activities":[
            "Precious metals or other high-value materials",
            "Hazardous materials, fuels, chemicals, or regulated waste",
        ],
        "essential_functions":"Manufacturing\r\nand secure fulfillment",
        "maximum_tolerable_downtime":"4–24 hours",
        "existing_program_maturity":"Partially documented or inconsistently applied",
        "internal_implementation_capacity":"Need Salus implementation support",
        "primary_objective":"Facility or operational protection improvements; Continuity and recovery capability",
        "external_requirements":"Insurance or underwriting concern",
        "recent_concerns":"Continuity\nand competing resources",
        "desired_timing":"Within 90 days",
        "decision_authority":"Executive leadership",
        "records_coordinator_role":"Operations manager",
        "investment_range":"Need phased options",
    }
    missing_scope_notice={k:v for k,v in submission_payload.items() if k not in ("access_scope_acknowledged","access_scope_notice_version")}
    assert client.post("/public/protection-advisor/submit",headers=headers,json=missing_scope_notice).status_code==422
    assert client.post("/public/protection-advisor/submit",headers=headers,json={**submission_payload,"access_scope_acknowledged":False}).status_code==400
    assert client.post("/public/protection-advisor/submit",headers=headers,json={**submission_payload,"access_scope_notice_version":"SPA-LEVEL1A-ACCESS-BOUNDARY-0.9.0"}).status_code==400
    submitted=client.post("/public/protection-advisor/submit",headers=headers,json=submission_payload)
    assert submitted.status_code==200,submitted.text
    with sqlite3.connect(db_path) as conn:
        saved_profile=json.loads(conn.execute(
            "SELECT profile_json FROM advisor_public_service_profiles ORDER BY rowid DESC LIMIT 1"
        ).fetchone()[0])
    assert saved_profile["facility_locations"]=="Central Texas\nHill Country"
    assert saved_profile["essential_functions"]=="Manufacturing\nand secure fulfillment"
    assert saved_profile["primary_objective"]=="Facility or operational protection improvements; Continuity and recovery capability"
    assert saved_profile["access_scope_acknowledged"] is True
    assert saved_profile["access_scope_notice_version"]=="SPA-LEVEL1A-ACCESS-BOUNDARY-1.1.0"
    assert saved_profile["recent_concerns"]=="Continuity\nand competing resources"
    result=submitted.json()["result"]
    assert result["status"]=="Preliminary — Salus Review Required"
    package=submitted.json()["package"]
    assert "on Wix costs $1,495" in package["notice"] and "$1,500" not in package["notice"]
    assert package["version"]=="SPA-PACKAGE-RECOMMENDATION-2.8.0"
    assert package["primary_service"]["title"]=="Level 1A SalCAPA™ Package"
    assert package["primary_service"]["level"]==1
    assert package["provisional_path"]["band"]=="B"
    assert "qualified Level 1A completion" in package["provisional_path"]["next_step"]
    assert package["scope_receipt"]["requested_boundary"]=="Two named manufacturing and fulfillment sites"
    assert package["scope_receipt"]["records_coordinator"]=="Operations manager"
    assert "organization chart" in package["scope_receipt"]["member_prepares"][0]
    assert package["scope_receipt"]["receipt_id"].startswith("SPA-RECEIPT-")
    assert "written scope" in package["scope_receipt"]["schedule_state"]
    assert len(package["scope_receipt"]["milestones"]) == 5
    assert len(package["scope_receipt"]["choices"]) == 4
    assert package["sequence"][0]=="Level 1A first — one integrated client report for one named unit"
    assert result["preliminary_hypothesis"]["working_assumption"]
    assert any(value is not None for value in result["mission_area_scores"].values())
    assert 1<=len(package["services"])<=4
    assert all(item["level"]>=1 for item in package["services"])
    assert all(item["capabilities"] and item["why"] for item in package["services"])
    assert package["core_capabilities_considered"]==32
    assert package["sequence"]
    identity=submitted.json()["report_identity"]
    assert identity["protected_member_code_name"]=="Blue Lantern"
    assert identity["project_code_name"]=="Steady Harbor"
    assert identity["handling_profile"]=="Federal CUI"
    assert identity["handling_status"]=="Pending Salus Review"
    assert identity["revision_no"]==1
    next_step = package["provisional_path"]["next_step"]
    assert "on Wix costs $1,495" in next_step and "$1,500" not in next_step
    pricing = package["scope_receipt"]["price_state"]
    assert pricing.startswith("The Level 1A Assessment on Wix costs $1,495")
    assert "only to the separate Access agreement" in pricing and "$1,500" in pricing
    from contextlib import closing
    with closing(sqlite3.connect(db_path)) as mailbox:
        messages = mailbox.execute(
            "SELECT body_text, state, error_code FROM advisor_public_notification_outbox WHERE audience='Participant'"
        ).fetchall()
    assert len(messages) == 1
    body, state, error = messages[0]
    assert (state, error) == ("Pending", "delivery_not_configured")
    assert body.count("$1,495") == 1 and "$1,500" not in body
    assert "on Wix costs $1,495" in body and "restricted Wix intake" in body
    notifications=submitted.json()["notifications"]
    assert {row["audience"] for row in notifications}=={"Participant","Salus Reviewer"}
    engagement_scope=submitted.json()["engagement_scope"]
    assert engagement_scope["organization_name"]=="Public Pilot Organization"
    assert engagement_scope["engagement_name"]=="Steady Harbor"
    assert engagement_scope["functional_area"]=="Two named manufacturing and fulfillment sites"

    # The 24-hour advisor token is a security credential, not a result-retention limit.
    # Even after that token's stored expiry, a fresh account login must recover the
    # submitted result and exact package for the retained account record.
    conn=sqlite3.connect(db_path)
    conn.execute("UPDATE advisor_public_sessions SET expires_at='2000-01-01T00:00:00+00:00'")
    conn.commit()
    conn.close()
    logged_out_after_submit=client.post("/public/protection-advisor/logout",headers=headers,json={})
    assert logged_out_after_submit.status_code==200
    retained=client.post("/public/protection-advisor/login",json={
        "email":"contact@example.com","password":"Correct-Horse-Battery-2026"
    })
    assert retained.status_code==200,retained.text
    retained_payload=retained.json()
    assert retained_payload["assessment_status"]=="Submitted"
    assert retained_payload["result"]==result
    assert retained_payload["package"]==package
    assert retained_payload["submitted_at"]
    assert retained_payload["report_identity"]["project_code_name"]=="Steady Harbor"
    assert len(retained_payload["assessments"])==1
    original_session=retained_payload["assessments"][0]["session_key"]
    assert retained_payload["assessments"][0]["engagement_name"]=="Steady Harbor"
    headers={"X-CSRF-Token":retained_payload["csrf_token"]}

    refused_additional=client.post(
        "/public/protection-advisor/assessments",
        headers={"X-CSRF-Token":"wrong"},
        json={"organization_type":"Business"},
    )
    assert refused_additional.status_code==403
    additional=client.post(
        "/public/protection-advisor/assessments",
        headers=headers,
        json={"organization_type":"Business"},
    )
    assert additional.status_code==200,additional.text
    additional_payload=additional.json()
    assert additional_payload["assessment_status"]=="Active"
    assert len(additional_payload["assessments"])==2
    assert additional_payload["session_key"]!=original_session
    headers={"X-CSRF-Token":additional_payload["csrf_token"]}

    reopened=client.post(
        "/public/protection-advisor/assessments/select",
        headers=headers,
        json={"session_key":original_session},
    )
    assert reopened.status_code==200,reopened.text
    reopened_payload=reopened.json()
    assert reopened_payload["assessment_status"]=="Submitted"
    assert reopened_payload["result"]==result
    assert len(reopened_payload["assessments"])==2
    headers={"X-CSRF-Token":reopened_payload["csrf_token"]}

    revised=client.post("/public/protection-advisor/report-identity",headers=headers,json={
        "protected_member_code_name":"Blue Lantern",
        "project_code_name":"Steady Harbor Two",
        "handling_profile":"Commercial Confidential",
        "handling_authority":"","designating_agency":"","contract_reference":"",
        "dissemination_controls":"Authorized recipients only",
    })
    assert revised.status_code==200,revised.text
    revised_identity=revised.json()["report_identity"]
    assert revised_identity["revision_no"]==2
    assert revised_identity["project_code_name"]=="Steady Harbor Two"
    assert revised_identity["handling_status"]=="Approved by Default Policy"

    conn=sqlite3.connect(db_path)
    conn.row_factory=sqlite3.Row
    session=conn.execute("SELECT * FROM advisor_public_sessions").fetchone()
    submission=conn.execute("SELECT * FROM advisor_public_submissions").fetchone()
    profile=conn.execute("SELECT * FROM advisor_public_service_profiles").fetchone()
    account=conn.execute("SELECT * FROM advisor_public_accounts").fetchone()
    assert account["email"]=="contact@example.com"
    assert session["status"]=="Submitted"
    assert submission["questionnaire_version"]=="SPA-PUBLIC-QUESTIONNAIRE-2.4.0"
    assert profile["profile_version"]=="SPA-SERVICE-PROFILE-2.5.0"
    assert json.loads(profile["profile_json"])["covered_operation_tags"]==[
        "Manufacturing or industrial work","Warehouse or distribution"]
    assert json.loads(profile["profile_json"])["records_coordinator_role"]=="Operations manager"
    assert conn.execute("SELECT COUNT(*) FROM advisor_public_profile_drafts").fetchone()[0]==0
    assert conn.execute("SELECT COUNT(*) FROM advisor_relationship_portfolios").fetchone()[0]==1
    assert conn.execute("SELECT COUNT(*) FROM advisor_relationship_engagements").fetchone()[0]==1
    assert conn.execute("SELECT COUNT(*) FROM advisor_relationship_assessments").fetchone()[0]==1
    identity_rows=conn.execute("SELECT * FROM advisor_public_report_identity_revisions ORDER BY revision_no").fetchall()
    assert len(identity_rows)==2
    assert identity_rows[0]["project_code_name"]=="Steady Harbor"
    assert identity_rows[1]["project_code_name"]=="Steady Harbor Two"
    assert identity_rows[0]["content_sha256"]
    review_row=dict(submission)
    review_row["notification_state"]="Pending"
    submission_key=submission["submission_key"]
    conn.close()

    # The account receives the exact PDF bytes for an identity revision on
    # repeat download; a newer identity revision does not overwrite it.
    import hashlib
    import public_protection_advisor as advisor_module
    os.environ["SALUS_ADVISOR_REPORT_OUTPUT_DIR"] = td
    saved_pdfs = {}
    render_count = []

    def fake_render(*, output_path, context, result, package):
        render_count.append(context.project_code_name)
        Path(output_path).write_bytes(b"%PDF-1.4\n" + context.project_code_name.encode("utf-8"))

    def fake_store(reference, revision_no, content):
        item_id = f"ITEM-{reference.split('-')[1]}-{revision_no:03d}-TEST"
        saved_pdfs[item_id] = content
        return {"item_id": item_id, "sha256": hashlib.sha256(content).hexdigest(),
                "size": len(content), "filename": f"{reference}-R{revision_no}.pdf"}

    def fake_read(item_id, expected_sha256, expected_size):
        content = saved_pdfs[item_id]
        assert len(content) == expected_size
        assert hashlib.sha256(content).hexdigest() == expected_sha256
        return content

    advisor_module.render_protection_advisor_pdf = fake_render
    advisor_module.report_fonts_available = lambda: True
    advisor_module.store_member_pdf = fake_store
    advisor_module.read_member_pdf = fake_read
    advisor_module.delete_member_pdf = lambda item_id: saved_pdfs.pop(item_id)
    receipt_render_count = []

    def fake_receipt_render(*, output_path, context, receipt):
        receipt_render_count.append(context.project_code_name)
        Path(output_path).write_bytes(b"%PDF-1.4\n" + receipt["receipt_id"].encode("utf-8")
                                      + b"\n" + context.project_code_name.encode("utf-8"))

    advisor_module.render_scope_receipt_pdf = fake_receipt_render
    latest_pdf = client.get("/public/protection-advisor/report.pdf", headers=headers)
    assert latest_pdf.status_code == 200, latest_pdf.text
    assert b"Steady Harbor Two" in latest_pdf.content
    again_pdf = client.get("/public/protection-advisor/report.pdf", headers=headers)
    assert again_pdf.content == latest_pdf.content
    assert render_count == ["Steady Harbor Two"]
    first_saved_receipt = client.get("/public/protection-advisor/scope-receipt.pdf", headers=headers)
    assert first_saved_receipt.status_code == 200, first_saved_receipt.text
    assert b"Steady Harbor Two" in first_saved_receipt.content
    # A prior identity that was never issued has no original PDF to retrieve.
    first_pdf = client.get("/public/protection-advisor/report.pdf?revision=1", headers=headers)
    assert first_pdf.status_code == 409, first_pdf.text
    newer = client.post("/public/protection-advisor/report-identity",headers=headers,json={
        "protected_member_code_name":"Blue Lantern",
        "project_code_name":"Steady Harbor Three",
        "handling_profile":"Commercial Confidential",
        "handling_authority":"","designating_agency":"","contract_reference":"",
        "dissemination_controls":"Authorized recipients only",
    })
    assert newer.status_code == 200, newer.text
    prior_pdf = client.get("/public/protection-advisor/report.pdf?revision=2", headers=headers)
    assert prior_pdf.status_code == 200, prior_pdf.text
    assert prior_pdf.content == latest_pdf.content
    newest_pdf = client.get("/public/protection-advisor/report.pdf", headers=headers)
    assert newest_pdf.status_code == 200, newest_pdf.text
    assert b"Steady Harbor Three" in newest_pdf.content
    assert render_count == ["Steady Harbor Two", "Steady Harbor Three"]
    latest_receipt = client.get("/public/protection-advisor/scope-receipt.pdf", headers=headers)
    assert latest_receipt.status_code == 200, latest_receipt.text
    assert b"Steady Harbor Three" in latest_receipt.content
    same_receipt = client.get("/public/protection-advisor/scope-receipt.pdf", headers=headers)
    assert same_receipt.content == latest_receipt.content
    assert receipt_render_count == ["Steady Harbor Two", "Steady Harbor Three"]
    prior_receipt = client.get("/public/protection-advisor/scope-receipt.pdf?revision=2", headers=headers)
    assert prior_receipt.status_code == 200
    assert prior_receipt.content == first_saved_receipt.content
    missing_old_receipt = client.get("/public/protection-advisor/scope-receipt.pdf?revision=1", headers=headers)
    assert missing_old_receipt.status_code == 409
    # An Advisor session cookie alone cannot retrieve a retained Member receipt.
    other_client = TestClient(app_module.app)
    original_session_cookie = client.cookies.get("salus_advisor_session")
    assert original_session_cookie
    other_client.cookies.set("salus_advisor_session", original_session_cookie)
    no_account_receipt = other_client.get("/public/protection-advisor/scope-receipt.pdf", headers=headers)
    assert no_account_receipt.status_code == 401
    # Even another valid Part 2 account cannot pair its login with this session.
    separate_client = TestClient(app_module.app)
    other_started = separate_client.post("/public/protection-advisor/session", json={
        "organization_type":"Business", "primary_consent":True,
        "secondary_deidentified_consent":False,
    })
    assert other_started.status_code == 200, other_started.text
    other_headers = {"X-CSRF-Token":other_started.json()["csrf_token"]}
    other_account = separate_client.post("/public/protection-advisor/account", headers=other_headers, json={
        "email":"other-contact@example.com", "password":"Separate-Account-2026",
        "detailed_assessment_acknowledged":True, "identifiable_retention_consent":True,
    })
    assert other_account.status_code == 200, other_account.text
    separate_account_cookie = separate_client.cookies.get("salus_advisor_account")
    assert separate_account_cookie
    separate_client.cookies.clear()
    separate_client.cookies.set("salus_advisor_session", original_session_cookie)
    separate_client.cookies.set("salus_advisor_account", separate_account_cookie)
    cross_account_receipt = separate_client.get("/public/protection-advisor/scope-receipt.pdf", headers=headers)
    assert cross_account_receipt.status_code == 403
    cross_account_older = separate_client.get("/public/protection-advisor/scope-receipt.pdf?revision=2", headers=headers)
    assert cross_account_older.status_code == 403
    conn = sqlite3.connect(db_path)
    assert conn.execute("SELECT COUNT(*) FROM advisor_public_member_report_snapshots").fetchone()[0] == 2
    assert conn.execute("SELECT COUNT(*) FROM advisor_public_scope_receipt_snapshots").fetchone()[0] == 2
    conn.close()

    review_page_html=_review_page([review_row])
    review_detail_html=_review_detail(review_row,dict(identity_rows[-1]))
    assert "Public Pilot Organization" in review_page_html
    assert "Assessment Contact" in review_detail_html
    assert "Steady Harbor Two" in review_detail_html
    assert "Commercial Confidential" in review_detail_html
    assert '<header class="salus-header">' in review_page_html
    assert '<header class="salus-header">' in review_detail_html
    assert "font-size:56px" in review_page_html
    assert "font-size:56px" in review_detail_html

    # Different capability conditions and profile facts must produce different packages and levels.
    business_questions=_questions("Business")
    validated={q["key"]:{"answer_state":"Validated"} for q in business_questions}
    cyber_answers={k:dict(v) for k,v in validated.items()}
    for key in ("dependency_map","continuity","degraded_communications","recovery_targets"):
        cyber_answers[key]={"answer_state":"No"}
    threat_answers={k:dict(v) for k,v in validated.items()}
    for key in ("reporting","decision_authority","life_safety_response"):
        threat_answers[key]={"answer_state":"No"}

    base_profile={
        "facility_scope":"One facility","personnel_range":"26–100",
        "affected_population_range":"101–500","specific_activities":[],
        "maximum_tolerable_downtime":"1–3 days",
        "existing_program_maturity":"Documented but not recently tested",
        "internal_implementation_capacity":"Shared or part-time personnel",
        "primary_objective":"Independent assessment and priorities",
        "external_requirements":"Future planning or budget decision",
        "desired_timing":"Within 90 days","decision_authority":"Executive leadership",
    }
    cyber_profile={**base_profile,
        "specific_activities":["Critical infrastructure, utilities, transportation, or logistics"],
        "maximum_tolerable_downtime":"Less than 4 hours",
        "primary_objective":"Continuity and recovery capability",
    }
    threat_profile={**base_profile,
        "specific_activities":["Public events, venues, hospitality, or mass gatherings"],
        "primary_objective":"Protective intelligence and monitoring",
        "external_requirements":"Recent incident or credible concern",
        "desired_timing":"Immediate concern",
    }
    multi_profile={**base_profile, "primary_objective":"Continuity and recovery capability; Training and exercises"}
    multi_package=_package_recommendation(business_questions,validated,multi_profile)
    assert any("stated outcome sought: Continuity and recovery capability" in str(x) for x in multi_package["services"]+multi_package["later_phase_services"])
    assert any("stated outcome sought: Training and exercises" in str(x) for x in multi_package["services"])
    cyber_package=_package_recommendation(business_questions,cyber_answers,cyber_profile)
    threat_package=_package_recommendation(business_questions,threat_answers,threat_profile)
    cyber_signature=[(x["key"],x["level"]) for x in cyber_package["services"]]
    threat_signature=[(x["key"],x["level"]) for x in threat_package["services"]]
    assert cyber_signature!=threat_signature
    assert "continuity" in {x["key"] for x in cyber_package["services"]}
    assert {"protective_intelligence","incident_support"} & {x["key"] for x in threat_package["services"]}

    deleted=client.post("/public/protection-advisor/delete",headers=headers,json={})
    assert deleted.status_code==200,deleted.text
    assert not saved_pdfs
    conn=sqlite3.connect(db_path)
    assert conn.execute("SELECT COUNT(*) FROM advisor_public_submissions").fetchone()[0]==0
    assert conn.execute("SELECT COUNT(*) FROM advisor_public_answer_revisions").fetchone()[0]==0
    assert conn.execute("SELECT COUNT(*) FROM advisor_public_notification_outbox").fetchone()[0]==0
    assert conn.execute("SELECT COUNT(*) FROM advisor_public_service_profiles").fetchone()[0]==0
    assert conn.execute("SELECT COUNT(*) FROM advisor_public_member_report_snapshots").fetchone()[0]==0
    assert conn.execute("SELECT COUNT(*) FROM advisor_public_scope_receipt_snapshots").fetchone()[0]==0
    assert conn.execute("SELECT status FROM advisor_public_sessions").fetchone()[0]=="Deleted"
    conn.close()


# Exercise the repository's approved Word template through the production renderer.
# This guards against template page boundaries that are represented as Word
# section breaks rather than explicit page-break runs.
from protection_advisor_docx_report import render_protection_advisor_docx
from salcapa_m365_advisor_reports import _trusted_pdf_conversion_url
from protection_advisor_report_contract import build_report_context
from docx import Document

assert _trusted_pdf_conversion_url("https://eastus1-mediap.svc.ms/transform/pdf?provider=spo")
assert _trusted_pdf_conversion_url("https://salussolutions.sharepoint.com/download/report.pdf")
assert not _trusted_pdf_conversion_url("https://example.com/report.pdf")

with tempfile.TemporaryDirectory() as report_td:
    report_path = Path(report_td) / "acceptance.docx"
    render_protection_advisor_docx(
        template_path=ROOT / "Protection Advisor Report Template.docx",
        output_path=report_path,
        context=build_report_context(
            client_code_name="Acceptance Member",
            project_code_name="Acceptance Project",
            organization_type="Business",
            government_or_public_service_role="Not provided",
            assessment_authority_or_sponsor="Salus reviewer",
            information_handling="Confidential",
            report_reference="SPA-REPORT-CI-ACCEPTANCE",
            generated_at=datetime.now(timezone.utc),
        ),
        part1_text="Part 1 acceptance content",
        part2_text="Part 2 acceptance content",
    )
    rendered = Document(report_path)
    assert len(rendered.sections) >= 3
    rendered_text = [paragraph.text for paragraph in rendered.paragraphs]
    rendered_text.extend(
        paragraph.text
        for table in rendered.tables
        for row in table.rows
        for cell in row.cells
        for paragraph in cell.paragraphs
    )
    assert "Protection Advisor Scope and Readiness Report" in "\n".join(rendered_text)

    results_footer = rendered.sections[-1].footer
    image_relationships = [
        relationship
        for relationship in results_footer.part.rels.values()
        if relationship.reltype.endswith("/image")
    ]
    assert image_relationships, "results footer lost the template logo relationship"
    embedded_ids = set(results_footer._element.xpath(".//@r:embed"))
    assert embedded_ids <= set(results_footer.part.rels), (
        "results footer contains an unresolved embedded-image relationship"
    )

print("public Protection Advisor smoke passed")
