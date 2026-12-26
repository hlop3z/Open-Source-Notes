import pytest

import blueprints as bp
import build
from test_blueprints_validate import CAPS, PROJECTS, valid  # noqa: F401  (fixture)


def errs(b):
    return bp.validate([b], CAPS, PROJECTS)[0]


def test_invalid_yaml_names_file(tmp_path):
    (tmp_path / "broken.yaml").write_text("title: [unclosed\n", encoding="utf-8")
    bps, errors = bp.load_blueprints(tmp_path)
    assert bps == [] and len(errors) == 1 and errors[0].startswith("broken.yaml: invalid YAML")


def test_roles_as_strings_is_error(valid):
    valid["roles"] = ["web-crawler"]
    assert any("roles[0] must be a mapping" in e for e in errs(valid))


def test_step_not_mapping_is_error(valid):
    valid["steps"][1] = "load"
    assert any("steps[1] must be a mapping" in e for e in errs(valid))


def test_steps_as_mapping_is_error(valid):
    valid["steps"] = {"a": 1}
    assert any("'steps' must be a list" in e for e in errs(valid))


def test_wrapper_string_is_error(valid):
    valid["wrapper"] = "cli"
    assert any("'wrapper' must be a mapping" in e for e in errs(valid))


@pytest.mark.parametrize("field", ["parameters", "variants"])
def test_parameters_and_variants_need_mappings(valid, field):
    valid[field] = ["region"]
    assert any(f"{field}[0] must be a mapping" in e for e in errs(valid))


@pytest.mark.parametrize("where", ["step_in", "step_out", "step_roles", "candidates", "related", "inputs", "risks"])
def test_list_fields_given_as_string_are_errors(valid, where):
    if where.startswith("step_"):
        valid["steps"][0][where[5:]] = "raw data"
    elif where == "candidates":
        valid["roles"][0]["candidates"] = "firecrawl/firecrawl"
    else:
        valid[where] = "foo"
    found = [e for e in errs(valid) if "must be a list" in e]
    assert len(found) == 1


def test_mermaid_uses_generated_node_ids():
    m = bp.mermaid([{"id": "end", "name": "End", "out": ["x"]}, {"id": "my step", "name": "B", "in": ["x"]}])
    assert 's1["End"]' in m and 's2["B"]' in m and "s1 --> s2" in m
    assert "end[" not in m and "--> end" not in m


def test_pipe_escaped_in_roles_table():
    b = {
        "id": "x", "title": "X", "domain": "business", "uses": ["internal"], "status": "draft", "summary": "S.",
        "roles": [{"role": "crm", "why": "a | b", "candidates": []}],
        "steps": [{"id": "a", "name": "A"}, {"id": "b", "name": "B"}],
    }
    assert "a \\| b" in bp.render(b, {})


def test_null_project_capabilities_ok():
    cats = [{"id": "dev", "projects": [{"name": "n8n", "capabilities": None}]}]
    assert build.check_project_capabilities(cats, set()) == []


def test_string_project_capabilities_is_error():
    cats = [{"id": "dev", "projects": [{"name": "n8n", "capabilities": "web-crawler"}]}]
    assert build.check_project_capabilities(cats, {"web-crawler"}) == [
        "dev.yaml: n8n: 'capabilities' must be a list"
    ]
