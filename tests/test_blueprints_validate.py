import copy

import pytest

import blueprints as bp

CAPS = {"web-crawler", "crm", "small-llm"}
PROJECTS = {
    "firecrawl/firecrawl": {"name": "Firecrawl", "status": "candidate", "capabilities": ["web-crawler"]},
    "twentyhq/twenty": {"name": "Twenty", "status": "idea", "capabilities": ["crm"]},
    "old/tool": {"name": "Old", "status": "dropped", "capabilities": ["crm"]},
}


@pytest.fixture
def valid():
    return {
        "id": "leads",
        "title": "Leads",
        "domain": "business", "uses": ["internal"],
        "status": "draft",
        "summary": "Find leads.",
        "roles": [
            {"role": "web-crawler", "why": "collect", "candidates": ["firecrawl/firecrawl"], "required": True},
            {"role": "crm", "why": "store", "candidates": ["twentyhq/twenty"]},
        ],
        "steps": [
            {"id": "collect", "name": "Collect", "executor": "tool", "roles": ["web-crawler"], "in": ["icp"], "out": ["list"]},
            {"id": "load", "name": "Load", "executor": "tool", "roles": ["crm"], "in": ["list"], "out": ["crm"]},
        ],
        "wrapper": {"fit": "cli"},
    }


def check(b, others=()):
    return bp.validate([b, *others], CAPS, PROJECTS)


def errs(b):
    return check(b)[0]


def test_valid_blueprint_passes(valid):
    assert check(valid) == ([], [])


def test_missing_required_field(valid):
    del valid["summary"]
    assert any("missing 'summary'" in e for e in errs(valid))


def test_too_few_steps(valid):
    valid["steps"] = valid["steps"][:1]
    assert any("at least 2 steps" in e for e in errs(valid))


def test_bad_domain(valid):
    valid["domain"] = "cooking"
    assert any("cooking" in e for e in errs(valid))


def test_bad_executor(valid):
    valid["steps"][0]["executor"] = "robot"
    assert any("robot" in e for e in errs(valid))


def test_bad_wrapper_fit(valid):
    valid["wrapper"]["fit"] = "grpc"
    assert any("grpc" in e for e in errs(valid))


def test_unknown_role(valid):
    valid["roles"][1]["role"] = "nope"
    valid["steps"][1]["roles"] = ["nope"]
    assert any("unknown role 'nope'" in e for e in errs(valid))


def test_step_role_not_declared(valid):
    valid["steps"][1]["roles"] = ["small-llm"]
    assert any("not declared" in e for e in errs(valid))


def test_duplicate_step_id(valid):
    valid["steps"][1]["id"] = "collect"
    assert any("duplicate step" in e for e in errs(valid))


def test_candidate_not_in_catalog(valid):
    valid["roles"][0]["candidates"] = ["ghost/repo"]
    assert any("not in catalog" in e for e in errs(valid))


def test_candidate_repo_case_insensitive(valid):
    valid["roles"][0]["candidates"] = ["Firecrawl/Firecrawl"]
    assert errs(valid) == []


def test_dropped_candidate_errors(valid):
    valid["roles"][1]["candidates"] = ["old/tool"]
    assert any("dropped" in e for e in errs(valid))


def test_candidate_status_allowed(valid):
    assert PROJECTS["firecrawl/firecrawl"]["status"] == "candidate"
    assert errs(valid) == []


def test_empty_candidates_allowed(valid):
    valid["roles"][1]["candidates"] = []
    assert errs(valid) == []


def test_unknown_related(valid):
    valid["related"] = ["missing-bp"]
    assert any("missing-bp" in e for e in errs(valid))


def test_known_related_ok(valid):
    other = copy.deepcopy(valid)
    other["id"] = "other"
    valid["related"] = ["other"]
    assert check(valid, [other])[0] == []


def test_missing_capability_warns(valid):
    valid["roles"][0]["role"] = "small-llm"
    valid["steps"][0]["roles"] = ["small-llm"]
    errors, warnings = check(valid)
    assert errors == []
    assert warnings == ["leads.yaml: firecrawl/firecrawl is a candidate for 'small-llm' but lacks that capability"]


def test_empty_blueprint_file_reports_error(tmp_path):
    (tmp_path / "x.yaml").write_text("", encoding="utf-8")
    assert bp.load_blueprints(tmp_path) == ([], ["x.yaml: not a mapping"])


def test_load_blueprints_sets_id_and_sorts(tmp_path):
    (tmp_path / "b.yaml").write_text("title: B\n", encoding="utf-8")
    (tmp_path / "a.yaml").write_text("title: A\n", encoding="utf-8")
    bps, errors = bp.load_blueprints(tmp_path)
    assert [b["id"] for b in bps] == ["a", "b"] and errors == []


def test_missing_blueprint_dir(tmp_path):
    assert bp.load_blueprints(tmp_path / "none") == ([], [])


def test_null_roles_and_steps_do_not_crash(valid):
    valid["roles"] = None
    valid["steps"] = None
    assert errs(valid)
