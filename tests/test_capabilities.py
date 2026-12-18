import build


def write(tmp_path, text):
    p = tmp_path / "capabilities.yaml"
    p.write_text(text, encoding="utf-8")
    return p


def test_load_capabilities_ok(tmp_path):
    p = write(tmp_path, """
title: Capabilities
capabilities:
  - {id: workflow-engine, title: Workflow engine, description: Runs automations.}
  - {id: identity, title: Identity, description: Login.}
""")
    caps, errors = build.load_capabilities(p)
    assert [c["id"] for c in caps] == ["workflow-engine", "identity"]
    assert errors == []


def test_duplicate_capability_id_errors(tmp_path):
    p = write(tmp_path, """
capabilities:
  - {id: identity, title: A}
  - {id: identity, title: B}
""")
    _, errors = build.load_capabilities(p)
    assert any("duplicate" in e for e in errors)


def test_bad_capability_id_errors(tmp_path):
    p = write(tmp_path, "capabilities:\n  - {id: Web Scraper, title: X}\n")
    _, errors = build.load_capabilities(p)
    assert any("kebab" in e for e in errors)


def test_missing_capabilities_file_is_empty_vocab(tmp_path):
    assert build.load_capabilities(tmp_path / "nope.yaml") == ([], [])


def test_unknown_project_capability():
    cats = [{"id": "dev", "projects": [{"name": "n8n", "capabilities": ["nope"]}]}]
    assert build.check_project_capabilities(cats, {"workflow-engine"}) == [
        "dev.yaml: n8n: unknown capability 'nope'"
    ]


def test_projects_by_repo_lowercases_and_adds_category():
    cats = [{"id": "dev", "projects": [{"name": "n8n", "repo": "N8N-io/n8n"}]}]
    out = build.projects_by_repo(cats)
    assert out["n8n-io/n8n"]["category"] == "dev"
