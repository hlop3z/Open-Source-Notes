import shutil
from pathlib import Path

import blueprints as bp
import build

PROJECTS = {
    "firecrawl/firecrawl": {"name": "Firecrawl", "status": "candidate", "url": "https://github.com/firecrawl/firecrawl", "capabilities": ["web-crawler"]},
    "twentyhq/twenty": {"name": "Twenty", "status": "idea", "url": "https://github.com/twentyhq/twenty", "capabilities": ["crm"]},
}
CAPS = [
    {"id": "web-crawler", "title": "Web crawler"},
    {"id": "crm", "title": "CRM"},
    {"id": "identity", "title": "Identity"},
]


def make_bp(**over):
    b = {
        "id": "leads",
        "title": "Leads",
        "domain": "business", "uses": ["internal"],
        "status": "draft",
        "summary": "Find leads. More text.",
        "roles": [
            {"role": "web-crawler", "why": "collect", "candidates": ["firecrawl/firecrawl"], "required": True},
            {"role": "identity", "why": "login", "candidates": [], "required": True},
        ],
        "steps": [
            {"id": "a", "name": "A", "executor": "tool", "roles": ["web-crawler"], "in": ["icp"], "out": ["list"]},
            {"id": "b", "name": "B", "executor": "agent", "in": ["List "], "out": ["crm"]},
        ],
    }
    b.update(over)
    return b


def test_mermaid_edges():
    steps = [
        {"id": "a", "name": "A", "out": ["x"]},
        {"id": "b", "name": "B", "in": ["x"], "out": ["y"]},
        {"id": "c", "name": "C", "in": ["Y"]},
    ]
    m = bp.mermaid(steps)
    assert m.startswith("```mermaid\nflowchart TD")
    assert "s1 --> s2" in m and "s2 --> s3" in m and "s1 --> s3" not in m


def test_mermaid_external_inputs_and_cycle():
    steps = [
        {"id": "a", "name": "A", "in": ["outside", "y"], "out": ["x"]},
        {"id": "b", "name": "B", "in": ["x"], "out": ["y"]},
    ]
    m = bp.mermaid(steps)
    assert "s1 --> s2" in m and "s2 --> s1" in m


def test_mermaid_escapes_quotes_in_names():
    m = bp.mermaid([{"id": "a", "name": 'Say "hi"'}, {"id": "b", "name": "B"}])
    assert 'Say "hi"' not in m


def test_render_marks_unreviewed_and_gap():
    md = bp.render(make_bp(), PROJECTS)
    assert "[Firecrawl](https://github.com/firecrawl/firecrawl) (unreviewed)" in md
    assert "_gap: none in catalog_" in md
    assert "s1 --> s2" in md


def test_render_omits_absent_sections():
    md = bp.render(make_bp(), PROJECTS)
    assert "## Variants" not in md
    assert "## Steps" in md


def test_index_lists_gaps():
    md = bp.index([make_bp()], CAPS, PROJECTS)
    gaps = md.split("## Gaps", 1)[1]
    assert "identity" in gaps
    assert "leads: identity" in gaps
    assert "[Leads](blueprints/leads.md)" in md


def test_usage_reverse_index():
    assert bp.usage([make_bp(), make_bp(id="zz")]) == {"firecrawl/firecrawl": ["leads", "zz"]}


def minimal_data(tmp_path):
    data = tmp_path / "data"
    (data / "projects").mkdir(parents=True)
    (data / "projects" / "dev.yaml").write_text(
        "title: Dev\nprojects:\n  - {name: Firecrawl, repo: firecrawl/firecrawl}\n",
        encoding="utf-8",
    )
    (data / "sources.yaml").write_text("title: Sources\nsources: []\n", encoding="utf-8")
    return data


def test_build_with_no_blueprints(tmp_path):
    data, dist = minimal_data(tmp_path), tmp_path / "dist"
    assert build.run(data, dist) == 0
    assert (dist / "BLUEPRINTS.md").exists()
    assert (dist / "CATALOG.md").exists()


def test_stale_rendered_files_removed(tmp_path):
    data, dist = minimal_data(tmp_path), tmp_path / "dist"
    (data / "capabilities.yaml").write_text(
        "capabilities:\n  - {id: web-crawler, title: Web crawler}\n", encoding="utf-8"
    )
    (data / "blueprints").mkdir()
    (data / "blueprints" / "one.yaml").write_text(
        "title: One\ndomain: research\nuses: [personal]\nstatus: draft\nsummary: S.\n"
        "roles: [{role: web-crawler, candidates: [firecrawl/firecrawl]}]\n"
        "steps:\n  - {id: a, name: A, executor: tool, out: [x]}\n  - {id: b, name: B, executor: human, in: [x]}\n",
        encoding="utf-8",
    )
    assert build.run(data, dist) == 0
    assert (dist / "blueprints" / "one.md").exists()
    assert "[One](blueprints/one.md)" in (dist / "CATALOG.md").read_text(encoding="utf-8")
    (data / "blueprints" / "one.yaml").unlink()
    assert build.run(data, dist) == 0
    assert not (dist / "blueprints" / "one.md").exists()


def test_build_fails_on_invalid_blueprint(tmp_path):
    data, dist = minimal_data(tmp_path), tmp_path / "dist"
    (data / "blueprints").mkdir()
    (data / "blueprints" / "bad.yaml").write_text("title: Bad\n", encoding="utf-8")
    assert build.run(data, dist) != 0
