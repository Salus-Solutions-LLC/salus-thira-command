"""Exercise real assessment policies and dashboard queries on fictional SQLite data."""
import ast
import json
import sqlite3
import subprocess
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from typing import Optional


APP = Path(__file__).resolve().parents[1] / "app.py"
FUNCTIONS = set("""
actor role tenant_id require protected_member_request accessible_assessment_ids
require_protected_member_authority require_salus_component_authority _observation_route_summary
list_ops_requests decide_ops_request complete_ops_request
assessment_row_for_request set_pilot_assessment_access list_pilot_users
sql_table_name _member_assessment_view list_table salcapa_workspace_contract
_cop_member_thread _list_cop_threads _money _decision_request_view
_list_cop_decisions _protective_readiness_summary salcapa_common_operating_picture
""".split())


class Rejected(Exception):
    pass


class MemoryDB(sqlite3.Connection):
    def close(self):
        # Request handlers share this in-memory fixture until the test closes it.
        pass


def _isolated_app(conn):
    """Skip startup and routing. Keep the application's own role and scope rules."""
    tree = ast.parse(APP.read_text(encoding="utf-8-sig"), filename=str(APP))
    scope = dict(Request=object, OpsResultIn=object, OpsRequestDecisionIn=object, PilotAssessmentAccessIn=object, Optional=Optional,
                 db=lambda: conn, auth_context=lambda req: req.ctx, HTTPException=Rejected,
                 now=lambda: "2026-12-13T12:00:00Z", security_event=lambda *args: None,
                 audit=lambda *args, **kwargs: None, sweep_overdue_assessments=lambda ids: None,
                 json=json, Decimal=Decimal)
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            name = getattr(node.targets[0], "id", "")
            if name in {"ROLE_PERMISSIONS", "PROTECTED_MEMBER_ROLES", "SQL_TABLE_NAMES"}:
                scope[name] = ast.literal_eval(node.value)
        if isinstance(node, ast.FunctionDef) and node.name in FUNCTIONS:
            node.decorator_list = []
            exec(compile(ast.Module(body=[node], type_ignores=[]), str(APP), "exec"), scope)

    # The service replaces this helper when it starts. Exercise the deployed
    # call path without running startup jobs or touching a live database.
    runtime = APP.with_name("salcapa_runtime.py")
    runtime_tree = ast.parse(runtime.read_text(encoding="utf-8-sig"), filename=str(runtime))
    wrapper = next(n for n in runtime_tree.body if isinstance(n, ast.FunctionDef)
                   and n.name == "_salcapa_operating_model_summary")
    scope["_base_protective_readiness_summary"] = scope["_protective_readiness_summary"]
    exec(compile(ast.Module(body=[wrapper], type_ignores=[]), str(runtime), "exec"), scope)
    scope["_protective_readiness_summary"] = scope[wrapper.name]

    # Use only literal schema blocks and the matching in-memory column migrations.
    init = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "init_db")
    schema = {"conn": conn}
    for stmt in init.body:
        if isinstance(stmt, ast.FunctionDef) and stmt.name == "ensure_column":
            exec(compile(ast.Module(body=[stmt], type_ignores=[]), str(APP), "exec"), schema)
        if not isinstance(stmt, ast.Expr) or not isinstance(stmt.value, ast.Call):
            continue
        call = stmt.value
        if not call.args or not all(isinstance(arg, ast.Constant) for arg in call.args):
            continue
        if getattr(call.func, "attr", "") == "executescript":
            conn.executescript(call.args[0].value)
        if getattr(call.func, "id", "") == "ensure_column" and call.args[0].value in {
            "assessments", "users", "improvements", "evidence", "accepted_risks"
        }:
            schema["ensure_column"](*(arg.value for arg in call.args))
    return scope


def _request(role, user_id):
    return SimpleNamespace(state=SimpleNamespace(), ctx={
        "user": f"Example {user_id}", "role": role, "user_id": user_id, "tenant_id": 1,
    })


class MemberAssignmentScope(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:", factory=MemoryDB)
        self.addCleanup(sqlite3.Connection.close, self.conn)
        self.conn.row_factory = sqlite3.Row
        self.app = _isolated_app(self.conn)
        self.admin = _request("System Administrator", 9)
        self.conn.executescript("""
            INSERT INTO tenants(id,name,slug,created_at) VALUES (1,'One','a',''),(2,'Two','b','');
            INSERT INTO assessments(id,tenant_id,name,organization,created_at,updated_at)
                VALUES (11,1,'A','One','',''),(12,1,'B','One','',''),(21,2,'C','Two','','');
            INSERT INTO cop_coordination_threads(tenant_id,assessment_id,subject,created_by,
                created_by_role,created_at,updated_at)
                SELECT tenant_id,id,name,'Example','Assessment Director','','' FROM assessments;
            INSERT INTO report_versions(tenant_id,assessment_id,assessment_version,status,
                snapshot_json,snapshot_sha256,created_by,created_at)
                SELECT tenant_id,id,1,'Released','{}','fixture','Example','' FROM assessments;
        """)

    def _assign(self, ids):
        change = SimpleNamespace(assessment_ids=ids, role_override="", sensitivity_clearance="Standard")
        return self.app["set_pilot_assessment_access"](1, change, self.admin)

    def _check(self, user, expected, assignments, scope, member):
        record = self.app["list_pilot_users"](self.admin)[0]
        self.assertEqual(record["assessment_ids"], assignments)
        self.assertEqual(record["assessment_scope"], scope)
        self.assertEqual(self.app["accessible_assessment_ids"](user), expected)
        rows = self.app["list_table"]("assessments", user)
        self.assertEqual(sorted(row["id"] for row in rows), expected)
        for aid in (11, 12, 21):
            read = self.app["assessment_row_for_request"]
            if aid in expected:
                self.assertEqual(read(user, aid)["id"], aid)
            else:
                with self.assertRaises(Rejected) as err:
                    read(user, aid)
                self.assertEqual(err.exception.args[0], 403)
        home = self.app["salcapa_common_operating_picture"](user)
        self.assertEqual("workspace_links" in home["workspace"], not member)
        if member:
            summary = [{k: row[k] for k in ("id", "organization", "name", "status")} for row in rows]
            self.assertEqual(home["see"]["member_assessments"], summary)
        else:
            self.assertNotIn("member_assessments", home["see"])
        threads = home["coordinate"]["threads"]
        for block in (threads, home["see"]["deliverables"]):
            self.assertEqual(sorted(row["assessment_id"] for row in block), expected)
        readiness = home["protective_readiness"]
        self.assertEqual(readiness["functional_ownership"]["coordinate"], "SalCAPA™")
        stage = next(s for s in readiness["stages"] if s["key"] == "coordinate")
        count = len(threads) if member else 2
        self.assertEqual(readiness["trace"]["coordination_threads"], count)
        self.assertEqual(stage["count"], count)
        self.assertEqual(stage["state"], "Active" if count else "No records")

    def test_cop_overflow_requires_current_assignment(self):
        self.app["AUTH_MODE"] = "session"
        self.conn.execute("INSERT INTO users(id,tenant_id,username,role,created_at,updated_at) "
                          "VALUES(1,1,'example','Client Executive','','')")
        user = _request("Client Executive", 1)
        for _ in range(23):
            self.conn.execute("INSERT INTO report_versions(tenant_id,assessment_id,assessment_version,status,"
                              "snapshot_json,snapshot_sha256,created_by,created_at) "
                              "SELECT tenant_id,id,1,'Released','{}','private','Example','' FROM assessments")
        for aid in [11, 12]:
            self._assign([aid])
            home = self.app["salcapa_common_operating_picture"](user)
            front = home["see"]["deliverables"]
            extra = home["map_remaining"]["deliverables"]
            self.assertEqual((len(front),len(extra)), (20,4))
            expected = {r[0] for r in self.conn.execute(
                "SELECT id FROM report_versions WHERE assessment_id=?",(aid,))}
            self.assertEqual({r["id"] for r in front+extra},expected)
            for record in extra:
                self.assertEqual(set(record),{"id","status","report_type"})
        self._assign([])
        self.assertFalse(self.app["salcapa_common_operating_picture"](user)["map_remaining"])

    def _exercise(self, role, member):
        self.conn.execute("INSERT INTO users(id,tenant_id,username,role,created_at,updated_at) "
                          "VALUES(1,1,'example',?,'','')", (role,))
        user = _request(role, 1)
        initial = [] if member else [11, 12]
        default = "none" if member else "organization"
        for mode in ("session", "oidc"):
            with self.subTest(mode=mode, role=role):
                self.app["AUTH_MODE"] = mode
                self._check(user, initial, [], default, member)
                self._assign([11])
                self._check(user, [11], [11], "assigned", member)
                self._assign([12])
                with self.assertRaises(Rejected) as err:
                    self._assign([11, 21])
                self.assertEqual(err.exception.args[0], 422)
                self._check(user, [12], [12], "assigned", member)
                self._assign([12, 11, 11])
                self.conn.execute("INSERT INTO assessment_access(user_id,assessment_id,created_at) "
                                  "VALUES(1,21,'')")  # Stale mapping from another organization.
                self._check(user, [11, 12], [11, 12], "assigned", member)
                self.assertEqual(self._assign([])["tenant_wide"], not member)
                self._check(user, initial, [], default, member)

    def _setup_operations(self, role):
        self.app["AUTH_MODE"] = "oidc"
        self.conn.execute("INSERT INTO users(id,tenant_id,username,role,created_at,updated_at) "
                          "VALUES(1,1,'example',?,'','')", (role,))
        self.conn.executemany("INSERT INTO ops_requests(id,tenant_id,assessment_id,source_type,title,"
                              "description,status,requested_by,requested_at,updated_at) "
                              "VALUES(?,?,?,'Manual','Fixture','Private','Requested','Staff','','')",
                              [(111,1,11), (112,1,12), (121,2,21), (130,1,None)])
        if "tenant_id" not in [r["name"] for r in self.conn.execute("PRAGMA table_info(audit_log)")]:
            self.conn.execute("ALTER TABLE audit_log ADD COLUMN tenant_id INTEGER")
        self.conn.execute("INSERT INTO audit_log(tenant_id,entity_type,entity_id,action,user_name,ts)"
                          " SELECT tenant_id,'ops_request',id,'Request','Staff','' FROM ops_requests")
        self.conn.commit()
        return _request(role,1)

    def _verify_operations(self, user, wanted):
        rows = self.app["list_ops_requests"](user)
        self.assertEqual(sorted(x["id"] for x in rows), wanted)
        if user.ctx["role"] in self.app["PROTECTED_MEMBER_ROLES"]:
            self.assertTrue(all("description" not in row for row in rows))
        history = self.app["list_table"]("audit_log",user)
        self.assertEqual(sorted(x["entity_id"] for x in history), wanted)
        home = self.app["salcapa_common_operating_picture"](user)
        self.assertEqual(sorted(x["id"] for x in home["see"]["operations"]), wanted)

    def test_operations_reassignment_and_decisions(self):
        user = self._setup_operations("Client Executive")
        decide = self.app["decide_ops_request"]
        data = SimpleNamespace(decision="Authorized", reason="Fixture", assigned_to="Team")
        self._verify_operations(user,[130])
        self._assign([11])
        self._verify_operations(user,[111,130])
        self._assign([12])
        self._verify_operations(user,[112,130])
        for denied in [111,121]:
            with self.assertRaises(Rejected):
                decide(denied,data,user)
        self.assertEqual(self.conn.execute("SELECT status FROM ops_requests WHERE id=111").fetchone()[0],"Requested")
        self.assertEqual(decide(112,data,user)["status"],"Authorized")
        with self.assertRaises(Rejected):
            decide(112,data,user)
        self._assign([])
        self._verify_operations(user,[130])
        self.assertEqual(decide(130,data,user)["status"],"Authorized")

    def test_contributor_cannot_authorize_assigned_operation(self):
        user = self._setup_operations("Contributor")
        self._assign([12])
        self._verify_operations(user,[112,130])
        with self.assertRaises(Rejected):
            self.app["decide_ops_request"](112,SimpleNamespace(),user)

    def test_operations_staff_completion_is_scoped(self):
        staff = self._setup_operations("Assessment Director")
        self._verify_operations(staff,[111,112,130])
        self._assign([12])
        self._verify_operations(staff,[112,130])
        self.conn.execute("UPDATE ops_requests SET status='Authorized'")
        self.conn.commit()
        complete = self.app["complete_ops_request"]
        data = SimpleNamespace(result_summary="Synthetic result")
        with self.assertRaises(Rejected):
            complete(111,data,staff)
        self.assertEqual(complete(112,data,staff)["operation"]["status"],"Completed")
        self.assertEqual([r[0] for r in self.conn.execute("SELECT assessment_id FROM reassessment_triggers")],[12])

    def test_client_executive(self):
        self._exercise("Client Executive", True)

    def test_contributor(self):
        self._exercise("Contributor", True)

    def test_staff_scope_unchanged(self):
        self._exercise("Assessment Director", False)

    def test_administrator_readback_preserves_effective_scope(self):
        self.app["AUTH_MODE"] = "oidc"
        self.conn.execute("INSERT INTO users(id,tenant_id,username,role,created_at,updated_at) "
                          "VALUES(1,1,'example','System Administrator','','')")
        self.assertTrue(self._assign([11])["tenant_wide"])
        self._check(_request("System Administrator", 1), [11, 12], [11], "organization", False)

    def test_read_only_scope_labels(self):
        subprocess.run(["node", str(Path(__file__).with_suffix(".cjs"))], check=True, timeout=30)

    def test_restricted_readback(self):
        self.app["AUTH_MODE"] = "oidc"
        for role in ("Client Executive", "Contributor", "Assessment Director", "Auditor"):
            with self.assertRaises(Rejected) as err:
                self.app["list_pilot_users"](_request(role, 1))
            self.assertEqual(err.exception.args[0], 403)


if __name__ == "__main__":
    unittest.main()
