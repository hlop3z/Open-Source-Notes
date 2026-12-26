import pytest

import blueprints as bp
import build
from test_blueprints_validate import CAPS, valid  # noqa: F401 (fixture)

N8N = {"name": "n8n", "status": "idea", "url": "https://github.com/n8n-io/n8n",
       "capabilities": ["crm", "web-crawler"], "limits": {"commercial": "internal business use only"}}
FREE = {"name": "Free", "status": "idea", "url": "https://github.com/a/free", "capabilities": ["crm", "web-crawler"]}
PROJECTS = {"n8n-io/n8n": N8N, "a/free": FREE}


@pytest.fixture
def b(valid):  # noqa: F811
    valid["uses"] = ["commercial", "internal"]
    valid["roles"][0]["candidates"] = ["n8n-io/n8n", "a/free"]
    valid["roles"][1]["candidates"] = ["a/free"]
    return valid


def check(b):
    return bp.validate([b], CAPS, PROJECTS)


def test_valid_uses_pass(b):
    assert check(b) == ([], [])


@pytest.mark.parametrize("value", [None, []])
def test_missing_or_empty_uses(b, value):
    b["uses"] = value
    assert any("missing 'uses'" in e for e in check(b)[0])


def test_unknown_use(b):
    b["uses"] = ["resale"]
    assert any("bad uses 'resale'" in e for e in check(b)[0])


def test_uses_as_string_is_one_error(b):
    b["uses"] = "commercial"
    errors = check(b)[0]
    assert len(errors) == 1 and "'uses' must be a list" in errors[0]


def test_unhashable_and_repeated_uses(b):
    b["uses"] = [{"x": 1}, "internal", "internal"]
    errors = check(b)[0]
    assert any("bad uses" in e for e in errors)
    assert any("duplicate use 'internal'" in e for e in errors)


def test_warns_when_every_candidate_is_limited(b):
    b["roles"][0]["candidates"] = ["n8n-io/n8n"]
    errors, warnings = check(b)
    assert errors == []
    assert len(warnings) == 1
    assert "web-crawler" in warnings[0] and "commercial" in warnings[0]


def test_no_warning_for_other_uses_or_gaps(b):
    b["roles"][0]["candidates"] = ["n8n-io/n8n"]
    b["uses"] = ["internal", "personal"]
    assert check(b) == ([], [])
    b["uses"] = ["commercial"]
    b["roles"][0]["candidates"] = []
    assert check(b) == ([], [])


def test_malformed_limits_do_not_crash_blueprint_validation(b):
    projects = {**PROJECTS, "a/free": {**FREE, "limits": "none"}}
    bp.validate([b], CAPS, projects)


@pytest.mark.parametrize("limits, text", [
    ("no selling", "'limits' must be a mapping"),
    ({"resale": "no"}, "unknown use 'resale'"),
    ({"commercial": ""}, "needs a short reason"),
    ({"commercial": True}, "needs a short reason"),
])
def test_bad_project_limits(limits, text):
    errors = build.check_project_limits([{"id": "dev", "projects": [{"name": "X", "limits": limits}]}])
    assert len(errors) == 1
    assert "dev.yaml: X" in errors[0] and text in errors[0]


def test_good_or_absent_project_limits():
    projects = [{"name": "X", "limits": {"commercial": "no"}}, {"name": "Y"}, {"name": "Z", "limits": None}]
    assert build.check_project_limits([{"id": "dev", "projects": projects}]) == []


def test_render_uses_and_limits_once(b):
    b["roles"][1]["candidates"] = ["n8n-io/n8n", "a/free"]
    md = bp.render(b, PROJECTS)
    assert "**Uses:** commercial, internal" in md
    line = "- [n8n](https://github.com/n8n-io/n8n) — commercial: internal business use only"
    assert md.count(line) == 1
    assert "[Free](https://github.com/a/free) —" not in md


def test_render_omits_limits_for_other_uses(b):
    b["uses"] = ["internal"]
    assert "License limits" not in bp.render(b, PROJECTS)


def test_index_groups_by_use_above_domains(b):
    md = bp.index([b], [], PROJECTS)
    section = md.split("## By use", 1)[1].split("## Business", 1)[0]
    assert "**Commercial**" in section and "**Internal**" in section and "**Personal**" not in section
    assert section.count("[Leads](blueprints/leads.md)") == 2
    assert "not that its license was cleared" in section
