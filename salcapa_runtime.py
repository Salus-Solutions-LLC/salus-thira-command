"""Development runtime composition for SalCAPA.

The governed v3.43 source archive remains byte-for-byte verifiable. Development
capabilities that have not yet been frozen into the next release are composed here
without modifying a frozen source snapshot. Once the candidate is all-green, the
combined source can be snapshotted and this composition point advanced normally.
"""
from pathlib import Path

from fastapi import HTTPException
from fastapi.responses import HTMLResponse

import app as core
from salops_preparedness import register_salops_preparedness
from personnel_assessment import register_personnel_assessment
from salintel_relationships import register_salintel_relationships
from salintel_research import register_salintel_research
from salintel_handoffs import register_salintel_handoffs
from facility_assessment import register_facility_assessment
from salcapa_commercial import register_salcapa_commercial
from salcapa_contextual_intake import register_salcapa_contextual_intake
from salcapa_audio_video_processing import register_salcapa_audio_video_processing
from salcapa_material_suggestions import register_salcapa_material_suggestions
from salcapa_visual_geospatial import register_salcapa_visual_geospatial
from salcapa_facility_imagery import register_salcapa_facility_imagery
from salcapa_facility_review_profiles import register_salcapa_facility_review_profiles
from salcapa_visual_object_processing import register_salcapa_visual_object_processing
from salcapa_handwriting_ocr_processing import register_salcapa_handwriting_ocr_processing
from salcapa_pdf_page_rendering import register_salcapa_pdf_page_rendering
from salcapa_m365_intake import register_m365_intake
from salcapa_m365_material_ingestion import register_m365_material_ingestion
from salcapa_m365_source_change import register_m365_source_change_control
from salcapa_knowledge_promotion import register_knowledge_promotion
from salcapa_knowledge_consideration import register_knowledge_consideration
from salintel_material_index import register_salintel_material_index
from salthira_material_evidence_routing import register_salthira_material_evidence_routing
from salcapa_demo_fixtures import register_demo_fixture_contract
from salcapa_demo_evaluator import register_demo_evaluator
from mission_map import register_mission_map
from salcapa_discovery import register_discovery
from salcapa_programs import register_programs
from salcapa_feeds import register_feeds
from salcapa_analytical_actions import register_analytical_actions
try:
    from salops_plan_assembly import register_salops_plan_assembly
except ModuleNotFoundError:  # Other capability workflows may not reconstruct this archive.
    register_salops_plan_assembly = None
try:
    from salcapa_assurance import register_salcapa_assurance
except ModuleNotFoundError:  # Other capability workflows may not reconstruct this archive.
    register_salcapa_assurance = None
try:
    from salintel_monitoring import register_salintel_monitoring
except ModuleNotFoundError:  # Other capability workflows may not reconstruct this archive.
    register_salintel_monitoring = None

register_salops_preparedness(core.app, core.__dict__)
register_salintel_relationships(core.app, core.__dict__)
register_salintel_research(core.app, core.__dict__)
register_personnel_assessment(core.app, core.__dict__)
register_salintel_handoffs(core.app, core.__dict__)
register_facility_assessment(core.app, core.__dict__)
if register_salintel_monitoring is not None:
    register_salintel_monitoring(core.app, core.__dict__)
if register_salcapa_assurance is not None:
    register_salcapa_assurance(core.app, core.__dict__)
if register_salops_plan_assembly is not None:
    register_salops_plan_assembly(core.app, core.__dict__)
register_salcapa_commercial(core.app, core.__dict__)
register_salcapa_contextual_intake(core.app, core.__dict__)
register_salcapa_audio_video_processing(core.app, core.__dict__)
register_salcapa_material_suggestions(core.app, core.__dict__)
register_salcapa_visual_geospatial(core.app, core.__dict__)
register_salcapa_facility_imagery(core.app, core.__dict__)
register_salcapa_facility_review_profiles(core.app, core.__dict__)
register_salcapa_visual_object_processing(core.app, core.__dict__)
register_salcapa_handwriting_ocr_processing(core.app, core.__dict__)
register_salcapa_pdf_page_rendering(core.app, core.__dict__)
register_m365_intake(core.app, core.__dict__)
register_m365_material_ingestion(core.app, core.__dict__)
register_m365_source_change_control(core.app, core.__dict__)
register_knowledge_promotion(core.app, core.__dict__)
register_knowledge_consideration(core.app, core.__dict__)
register_salintel_material_index(core.app, core.__dict__)
register_salthira_material_evidence_routing(core.app, core.__dict__)
register_demo_fixture_contract(core)
register_demo_evaluator(core)
register_mission_map(core.app, core.__dict__)
register_discovery(core)
register_programs(core)
register_feeds(core)
register_analytical_actions(core.app, core.__dict__)

SALCAPA_RELEASE_VERSION = "3.343"
core.app.state.salcapa_release_version = SALCAPA_RELEASE_VERSION

_base_production_readiness = core.production_readiness


def _production_readiness_with_knowledge_processor():
    result = _base_production_readiness()
    result["release_version"] = SALCAPA_RELEASE_VERSION
    status = dict(getattr(core.app.state, "knowledge_processing", {}) or {})
    result["knowledge_processing"] = {
        key: status.get(key)
        for key in (
            "state", "last_discovered", "last_promoted",
            "last_retry_required", "last_error_code",
            "last_retry_codes",
        )
    }
    return result


core.production_readiness = _production_readiness_with_knowledge_processor


_base_protective_readiness_summary = core._protective_readiness_summary


def _salcapa_operating_model_summary(conn, assessment_ids: list[int], tenant: int, *, visible_threads=None):
    """Present the approved functional architecture without assigning human authority to software."""
    result = _base_protective_readiness_summary(
        conn, assessment_ids, tenant, visible_threads=visible_threads
    )
    trace = result["trace"]
    result["promise"] = (
        "See with qualified intelligence. Decide with an assessed risk picture. "
        "Coordinate people, information, decisions, and action. Act through protective capability."
    )
    result["stages"] = [
        {"key": "see", "label": "See — SalINTEL™",
         "count": trace["qualified_signals"],
         "description": "Red: an unverified condition requires understanding; this is not a conclusion that the organization is unsafe."},
        {"key": "decide", "label": "Decide — SalTHIRA™ and authorized people",
         "count": trace["prioritized_improvements"] + trace["executive_decisions"],
         "description": "Orange: authorized people evaluate risk and priorities and decide what should happen."},
        {"key": "coordinate", "label": "Coordinate — SalCAPA™",
         "count": trace["coordination_threads"],
         "description": "Yellow: people, authority, resources, dependencies, and timing are being aligned."},
        {"key": "act", "label": "Act — SalOPS™",
         "count": trace["authorized_actions"],
         "description": "Light green: approved protective action is underway but is not yet fully verified."},
        {"key": "prove", "label": "Prove — cross-cutting assurance",
         "count": trace["completed_actions"] + trace["verified_actions"]
                  + trace["released_proof_records"],
         "description": "Full green: current evidence demonstrates the highest reasonably achievable protective condition within scope—not absolute safety."},
    ]
    for stage in result["stages"]:
        stage["state"] = "Active" if stage["count"] else "No records"
    result["functional_ownership"] = {
        "see": "SalINTEL™", "decide": "SalTHIRA™ plus authorized decision-makers",
        "coordinate": "SalCAPA™", "act": "SalOPS™", "prove": "Cross-cutting assurance",
    }
    return result


core._protective_readiness_summary = _salcapa_operating_model_summary


def _preparedness_index() -> str:
    path = Path(core.BASE_DIR) / "static" / "index.html"
    text = path.read_text(encoding="utf-8")
    edits = (
        ('<link rel="stylesheet" href="/static/salintel-domains.css" />',
         '<link rel="stylesheet" href="/static/salintel-domains.css" />\n<link rel="stylesheet" href="/static/salops-preparedness.css" />',
         '/static/salops-preparedness.css'),
        ('<button data-view="salops">Operations & Requests</button>',
         '<button data-view="salops">Operations & Requests</button><button data-view="salops_preparedness">Preparedness, Planning & Exercises</button>',
         'data-view="salops_preparedness"'),
        ('<button data-view="salops_preparedness">Preparedness, Planning & Exercises</button>',
         '<button data-view="salops_preparedness">Preparedness, Planning & Exercises</button><button data-view="salops_plan_assembly" data-salus-only="true">Emergency Plan Assembly</button>',
         'data-view="salops_plan_assembly"'),
        ('<button data-view="salops_plan_assembly" data-salus-only="true">Emergency Plan Assembly</button>',
         '<button data-view="salops_plan_assembly" data-salus-only="true">Emergency Plan Assembly</button><button data-view="analytical_actions">Analytical Actions</button>',
         'data-view="analytical_actions"'),
        ('<script src="/static/salintel-domains.js"></script>',
         '<script src="/static/salintel-domains.js"></script>\n<script src="/static/salops-preparedness.js"></script>',
         '/static/salops-preparedness.js'),
        ('<link rel="stylesheet" href="/static/salops-preparedness.css" />',
         '<link rel="stylesheet" href="/static/salops-preparedness.css" />\n<link rel="stylesheet" href="/static/personnel-assessment.css" />',
         '/static/personnel-assessment.css'),
        ('<link rel="stylesheet" href="/static/personnel-assessment.css" />',
         '<link rel="stylesheet" href="/static/personnel-assessment.css" />\n<link rel="stylesheet" href="/static/salintel-relationships.css" />',
         '/static/salintel-relationships.css'),
        ('<link rel="stylesheet" href="/static/salintel-relationships.css" />',
         '<link rel="stylesheet" href="/static/salintel-relationships.css" />\n<link rel="stylesheet" href="/static/salintel-research.css" />',
         '/static/salintel-research.css'),
        ('<link rel="stylesheet" href="/static/salintel-research.css" />',
         '<link rel="stylesheet" href="/static/salintel-research.css" />\n<link rel="stylesheet" href="/static/salintel-handoffs.css" />',
         '/static/salintel-handoffs.css'),
        ('<link rel="stylesheet" href="/static/salintel-handoffs.css" />',
         '<link rel="stylesheet" href="/static/salintel-handoffs.css" />\n<link rel="stylesheet" href="/static/facility-assessment.css" />',
         '/static/facility-assessment.css'),
        ('<link rel="stylesheet" href="/static/facility-assessment.css" />',
         '<link rel="stylesheet" href="/static/facility-assessment.css" />\n<link rel="stylesheet" href="/static/salintel-monitoring.css" />',
         '/static/salintel-monitoring.css'),
        ('<link rel="stylesheet" href="/static/salintel-monitoring.css" />',
         '<link rel="stylesheet" href="/static/salintel-monitoring.css" />\n<link rel="stylesheet" href="/static/salcapa-assurance.css" />',
         '/static/salcapa-assurance.css'),
        ('<link rel="stylesheet" href="/static/salcapa-assurance.css" />',
         '<link rel="stylesheet" href="/static/salcapa-assurance.css" />\n<link rel="stylesheet" href="/static/salcapa-contextual-guidance.css" />',
         '/static/salcapa-contextual-guidance.css'),
        ('<link rel="stylesheet" href="/static/salcapa-contextual-guidance.css" />',
         '<link rel="stylesheet" href="/static/salcapa-contextual-guidance.css" />\n<link rel="stylesheet" href="/static/salops-plan-assembly.css" />',
         '/static/salops-plan-assembly.css'),
        ('<link rel="stylesheet" href="/static/salops-plan-assembly.css" />',
         '<link rel="stylesheet" href="/static/salops-plan-assembly.css" />\n<link rel="stylesheet" href="/static/mission-map.css" />',
         '/static/mission-map.css'),
        ('<link rel="stylesheet" href="/static/mission-map.css" />',
         '<link rel="stylesheet" href="/static/mission-map.css" />\n<link rel="stylesheet" href="/static/salcapa-contextual-intake.css" />',
         '/static/salcapa-contextual-intake.css'),
        ('<link rel="stylesheet" href="/static/salcapa-contextual-intake.css" />',
         '<link rel="stylesheet" href="/static/salcapa-contextual-intake.css" />\n<link rel="stylesheet" href="/static/salcapa-material-review.css" />',
         '/static/salcapa-material-review.css'),
        ('<link rel="stylesheet" href="/static/salcapa-contextual-intake.css" />',
         '<link rel="stylesheet" href="/static/salcapa-contextual-intake.css" />\n<link rel="stylesheet" href="/static/salcapa-intake-review.css" />',
         '/static/salcapa-intake-review.css'),
        ('<link rel="stylesheet" href="/static/salcapa-material-review.css" />',
         '<link rel="stylesheet" href="/static/salcapa-material-review.css" />\n<link rel="stylesheet" href="/static/salcapa-material-suggestions.css" />',
         '/static/salcapa-material-suggestions.css'),
        ('<link rel="stylesheet" href="/static/salcapa-material-suggestions.css" />',
         '<link rel="stylesheet" href="/static/salcapa-material-suggestions.css" />\n<link rel="stylesheet" href="/static/salcapa-visual-geospatial.css" />',
         '/static/salcapa-visual-geospatial.css'),
        ('<link rel="stylesheet" href="/static/salcapa-visual-geospatial.css" />',
         '<link rel="stylesheet" href="/static/salcapa-visual-geospatial.css" />\n<link rel="stylesheet" href="/static/salcapa-facility-imagery.css" />',
         '/static/salcapa-facility-imagery.css'),
        ('<button data-view="common_operating_picture">Common Operating Picture</button><span class="nav-view-description">See what is happening, what matters, and what has changed.</span>',
         '<button data-view="common_operating_picture">Common Operating Picture</button><span class="nav-view-description">See what is happening, what matters, and what has changed.</span><button data-view="material_review" data-salus-only="true">Information Review</button><button data-view="mission_map">Mission Map</button><button data-view="prove">PROVE — Assurance & Results</button><button data-view="demo_environments" data-salus-only="true">Demonstration Environments</button>',
         'data-view="demo_environments"'),
        ('<button data-view="salintel_domains" data-salus-only="true">Type of Investigation</button>',
         '<button data-view="salintel_domains" data-salus-only="true">Type of Investigation</button><button data-view="personnel_assessments" data-salus-only="true">Personnel Assessment</button>',
         'data-view="personnel_assessments"'),
        ('<button data-view="personnel_assessments" data-salus-only="true">Personnel Assessment</button>',
         '<button data-view="personnel_assessments" data-salus-only="true">Personnel Assessment</button><button data-view="facility_assessments" data-salus-only="true">Facility Assessment</button>',
         'data-view="facility_assessments"'),
        ('<script src="/static/salops-preparedness.js"></script>',
         '<script src="/static/salops-preparedness.js"></script>\n<script src="/static/personnel-assessment.js"></script>',
         '/static/personnel-assessment.js'),
        ('<script src="/static/personnel-assessment.js"></script>',
         '<script src="/static/personnel-assessment.js"></script>\n<script src="/static/salintel-relationships.js"></script>',
         '/static/salintel-relationships.js'),
        ('<script src="/static/salintel-relationships.js"></script>',
         '<script src="/static/salintel-relationships.js"></script>\n<script src="/static/salintel-research.js"></script>',
         '/static/salintel-research.js'),
        ('<script src="/static/salintel-research.js"></script>',
         '<script src="/static/salintel-research.js"></script>\n<script src="/static/salintel-handoffs.js"></script>',
         '/static/salintel-handoffs.js'),
        ('<script src="/static/salintel-handoffs.js"></script>',
         '<script src="/static/salintel-handoffs.js"></script>\n<script src="/static/facility-assessment.js"></script>',
         '/static/facility-assessment.js'),
        ('<script src="/static/facility-assessment.js"></script>',
         '<script src="/static/facility-assessment.js"></script>\n<script src="/static/salintel-monitoring.js"></script>',
         '/static/salintel-monitoring.js'),
        ('<script src="/static/salintel-monitoring.js"></script>',
         '<script src="/static/salintel-monitoring.js"></script>\n<script src="/static/salcapa-display.js"></script>',
         '/static/salcapa-display.js'),
        ('<script src="/static/salcapa-display.js"></script>',
         '<script src="/static/salcapa-display.js"></script>\n<script src="/static/salcapa-assurance.js"></script>',
         '/static/salcapa-assurance.js'),
        ('<script src="/static/salcapa-assurance.js"></script>',
         '<script src="/static/salcapa-assurance.js"></script>\n<script src="/static/salops-plan-assembly.js"></script>',
         '/static/salops-plan-assembly.js'),
        ('<script src="/static/salops-plan-assembly.js"></script>',
         '<script src="/static/salops-plan-assembly.js"></script>\n<script src="/static/mission-map.js"></script>',
         '/static/mission-map.js'),
        ('<script src="/static/mission-map.js"></script>',
         '<script src="/static/mission-map.js"></script>\n<script src="/static/salcapa-analytical-actions.js"></script>',
         '/static/salcapa-analytical-actions.js'),
        ('<script src="/static/mission-map.js"></script>',
         '<script src="/static/mission-map.js"></script>\n<script src="/static/salcapa-contextual-intake.js"></script>',
         '/static/salcapa-contextual-intake.js'),
        ('<script src="/static/salcapa-contextual-intake.js"></script>',
         '<script src="/static/salcapa-contextual-intake.js"></script>\n<script src="/static/salcapa-material-review.js"></script>',
         '/static/salcapa-material-review.js'),
        ('<script src="/static/salcapa-contextual-intake.js"></script>',
         '<script src="/static/salcapa-contextual-intake.js"></script>\n<script src="/static/salcapa-intake-review.js"></script>',
         '/static/salcapa-intake-review.js'),
        ('<script src="/static/salcapa-material-review.js"></script>',
         '<script src="/static/salcapa-material-review.js"></script>\n<script src="/static/salcapa-material-suggestions.js"></script>',
         '/static/salcapa-material-suggestions.js'),
        ('<script src="/static/salcapa-material-suggestions.js"></script>',
         '<script src="/static/salcapa-material-suggestions.js"></script>\n<script src="/static/salcapa-visual-geospatial.js"></script>',
         '/static/salcapa-visual-geospatial.js'),
        ('<script src="/static/salcapa-visual-geospatial.js"></script>',
         '<script src="/static/salcapa-visual-geospatial.js"></script>\n<script src="/static/salcapa-facility-imagery.js"></script>',
         '/static/salcapa-facility-imagery.js'),
        ('<script src="/static/salcapa-facility-imagery.js"></script>',
         '<script src="/static/salcapa-facility-imagery.js"></script>\n<script src="/static/salcapa-facility-review-profiles.js"></script>',
         '/static/salcapa-facility-review-profiles.js'),
        ('<script src="/static/salcapa-visual-geospatial.js"></script>',
         '<script src="/static/salcapa-visual-geospatial.js"></script>\n<script src="/static/salcapa-handwriting-ocr.js"></script>',
         '/static/salcapa-handwriting-ocr.js'),
        ('<script src="/static/salcapa-handwriting-ocr.js"></script>',
         '<script src="/static/salcapa-handwriting-ocr.js"></script>\n<script src="/static/demo-environments.js"></script>',
         '/static/demo-environments.js'),
        ('<script src="/static/guidance.js"></script>',
         '<script src="/static/guidance.js"></script>\n<script src="/static/salcapa-contextual-guidance.js"></script>',
         '/static/salcapa-contextual-guidance.js'),
    )
    for marker, replacement, present in edits:
        if present in text:
            continue
        if text.count(marker) != 1:
            raise RuntimeError(f"Preparedness navigation marker is unavailable: {marker}")
        text = text.replace(marker, replacement, 1)
    # Version the composed assets after dependent navigation markers are resolved.
    for asset in ("/static/salops-preparedness.css", "/static/salops-preparedness.js"):
        text = text.replace(asset + '"', asset + '?v=proof319"')
    return text


try:
    PREPAREDNESS_INDEX = _preparedness_index()
except (OSError, RuntimeError) as exc:
    raise RuntimeError("SalOPS preparedness interface composition failed") from exc

# Replace only the user-facing root document. The verified static source remains
# unchanged on disk and all API/static routes retain the core application's guards.
core.app.router.routes[:] = [
    route for route in core.app.router.routes
    if not (
        getattr(route, "path", None) in ("/", "/api/system/mode")
        and "GET" in (getattr(route, "methods", None) or set())
    )
]


@core.app.get("/", response_class=HTMLResponse, include_in_schema=False)
def preparedness_root():
    if not PREPAREDNESS_INDEX:
        raise HTTPException(503, "SalCAPA interface unavailable")
    return HTMLResponse(PREPAREDNESS_INDEX)


@core.app.get("/api/system/mode", include_in_schema=False)
def salcapa_system_mode():
    result = dict(core.system_mode())
    result["version"] = SALCAPA_RELEASE_VERSION
    return result


app = core.app
# The UI consumes the shared stage color tokens; runtime text remains the authoritative non-color meaning.
