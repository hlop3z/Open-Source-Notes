# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Build dist/catalog.json and dist/CATALOG.md from data/*.yaml.

Usage: uv run scripts/build.py
"""

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA, DIST = ROOT / "data", ROOT / "dist"
STATUSES = {"candidate", "idea", "evaluating", "using", "dropped"}
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_categories():
    cats, errors, seen = [], [], {}
    for path in sorted((DATA / "projects").glob("*.yaml")):
        doc = load(path)
        for p in doc["projects"]:
            where = f"{path.name}: {p.get('name', '?')}"
            for field in ("name", "repo"):
                if not p.get(field):
                    errors.append(f"{where}: missing '{field}'")
            p.setdefault("status", "idea")
            if p["status"] not in STATUSES:
                errors.append(f"{where}: bad status '{p['status']}'")
            repo = p.get("repo", "").lower()
            if repo in seen:
                errors.append(f"{where}: duplicate repo (also in {seen[repo]})")
            seen[repo] = path.name
            p["url"] = f"https://github.com/{p.get('repo')}"
        cats.append({"id": path.stem, "title": doc["title"], "projects": doc["projects"]})
    return cats, errors


def load_capabilities(path):
    """Return (capabilities, errors). A missing file is an empty vocabulary."""
    if not path.exists():
        return [], []
    caps = (load(path) or {}).get("capabilities") or []
    errors, seen = [], set()
    for c in caps:
        cid = c.get("id")
        if not cid or not c.get("title"):
            errors.append(f"capabilities.yaml: {cid or '?'}: missing 'id' or 'title'")
            continue
        if not KEBAB.match(str(cid)):
            errors.append(f"capabilities.yaml: '{cid}' is not a kebab-case id")
        if cid in seen:
            errors.append(f"capabilities.yaml: duplicate id '{cid}'")
        seen.add(cid)
    return caps, errors


def check_project_capabilities(cats, cap_ids):
    return [
        f"{c['id']}.yaml: {p.get('name', '?')}: unknown capability '{cap}'"
        for c in cats
        for p in c["projects"]
        for cap in p.get("capabilities", [])
        if cap not in cap_ids
    ]


def projects_by_repo(cats):
    """Lowercased repo -> project dict, tagged with its category id."""
    out = {}
    for c in cats:
        for p in c["projects"]:
            p["category"] = c["id"]
            out[p.get("repo", "").lower()] = p
    return out


def to_markdown(cats, sources):
    out = ["# Open-Source Projects & Alternatives", "", "_Generated from `data/` — do not edit._", ""]
    for c in cats:
        out += [f"## {c['title']}", "", "| Project | Alternative to / Purpose | Status |", "| --- | --- | --- |"]
        for p in c["projects"]:
            what = ", ".join(p.get("replaces", [])) or p.get("purpose", "")
            out.append(f"| [{p['name']}]({p['url']}) | {what} | {p['status']} |")
        out.append("")
    out += [f"## {sources['title']}", ""]
    for s in sources["sources"]:
        api = f" ([API]({s['api']}))" if s.get("api") else ""
        out.append(f"- [{s['name']}]({s['url']}){api}")
    return "\n".join(out) + "\n"


def main():
    cats, errors = load_categories()
    caps, cap_errors = load_capabilities(DATA / "capabilities.yaml")
    errors += cap_errors + check_project_capabilities(cats, {c["id"] for c in caps})
    if errors:
        sys.exit("\n".join(errors))
    sources = load(DATA / "sources.yaml")
    DIST.mkdir(exist_ok=True)
    catalog = {"categories": cats, "sources": sources["sources"]}
    (DIST / "catalog.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    (DIST / "CATALOG.md").write_text(to_markdown(cats, sources), encoding="utf-8")
    print(f"{sum(len(c['projects']) for c in cats)} projects in {len(cats)} categories -> dist/")


if __name__ == "__main__":
    main()
