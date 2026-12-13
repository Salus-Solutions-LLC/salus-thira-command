"""Exercise the dashboard contract without opening a live session or database."""

import ast
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MEMBERS = {"Client Executive", "Contributor"}
STAFF = {
    "System Administrator", "Assessment Director", "Lead Assessor",
    "SME Assessor", "Program Owner", "Auditor",
}
DESTINATIONS = [
    {"description": "SharePoint", "url": "https://salussolutions.sharepoint.com/"},
    {"description": "Salus Knowledge Sources",
     "url": "https://salussolutions.sharepoint.com/sites/SalusKnowledgeSources"},
    {"description": "Outlook", "url": "https://outlook.office.com/"},
    {"description": "Teams", "url": "https://teams.microsoft.com/"},
]


def _isolated_app():
    """Load real policy values and functions, replacing only the authentication boundary."""
    path = ROOT / "app.py"
    tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
    names = {"actor", "role", "salcapa_workspace_contract"}
    scope = {"Request": dict, "auth_context": lambda request: request}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            name = getattr(node.targets[0], "id", None)
            if name in {"ROLE_PERMISSIONS", "PROTECTED_MEMBER_ROLES"}:
                scope[name] = ast.literal_eval(node.value)
        elif isinstance(node, ast.FunctionDef) and node.name in names:
            assert not node.decorator_list
            unit = ast.Module(body=[node], type_ignores=[])
            exec(compile(unit, str(path), "exec"), scope)
    return scope


def test_role_home_server_contract():
    scope = _isolated_app()
    permissions = scope["ROLE_PERMISSIONS"]
    assert set(permissions) == MEMBERS | STAFF
    assert scope["PROTECTED_MEMBER_ROLES"] == MEMBERS
    for mode in ("oidc", "session", "prototype", "unknown"):
        scope["AUTH_MODE"] = mode
        for role in sorted(STAFF | MEMBERS | {"Unrecognized"}):
            request = {"user": "Synthetic user", "role": role}
            home = scope["salcapa_workspace_contract"](request)
            assert home["role"] == role and home["user"] == request["user"]
            expected_write = "write" in permissions.get(role, set())
            assert home["can_coordinate"] is expected_write, (mode, role)
            if mode in {"oidc", "session"} and role in STAFF:
                # Exact destinations guard against introduced credentials and sharing grants.
                assert home["workspace_links"] == DESTINATIONS, (mode, role)
            else:
                assert "workspace_links" not in home, (mode, role)
            if role in MEMBERS:
                assert home["experience"] == "Protected Member"
                assert home["workspaces"] == [
                    "SalCAPA", "Intelligence", "Assessments", "Requests & Operations",
                ]
                assert not any(home["component_authority"].values())
                assert home["can_coordinate"] is (role == "Contributor")
            elif role in STAFF:
                assert home["experience"] == "Salus Personnel"
                assert home["can_coordinate"] is (role != "Auditor")
                if role == "Auditor":
                    assert not any(home["component_authority"].values())
            else:
                assert home["can_coordinate"] is False


def test_role_home_browser_contract():
    subprocess.run(["node", "tests/test_role_home.cjs"], cwd=ROOT, check=True, timeout=60)
