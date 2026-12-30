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

import blueprints

ROOT = Path(__file__).resolve().parent.parent
DATA, DIST = ROOT / "data", ROOT / "dist"
STATUSES = {"candidate", "idea", "evaluating", "using", "dropped"}
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_categories(data=DATA):
    cats, errors, seen = [], [], {}
    for path in sorted((data / "projects").glob("*.yaml")):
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
    errors = []
    for c in cats:
        for p in c["projects"]:
            where = f"{c['id']}.yaml: {p.get('name', '?')}"
            caps = p.get("capabilities")
            if caps is None:
                continue
            if not isinstance(caps, list):
                errors.append(f"{where}: 'capabilities' must be a list")
                continue
            errors += [f"{where}: unknown capability '{cap}'" for cap in caps if cap not in cap_ids]
    return errors


def check_project_limits(cats):
    """`limits` maps a blueprint use to a short reason the license restricts it."""
    errors = []
    for c in cats:
        for p in c["projects"]:
            where = f"{c['id']}.yaml: {p.get('name', '?')}"
            limits = p.get("limits")
            if limits is None:
                continue
            if not isinstance(limits, dict):
                errors.append(f"{where}: 'limits' must be a mapping")
                continue
            for use, why in limits.items():
                if use not in blueprints.USES:
                    errors.append(f"{where}: limits has unknown use '{use}'")
                elif not isinstance(why, str) or not why.strip():
                    errors.append(f"{where}: limits.{use} needs a short reason")
    return errors


def projects_by_repo(cats):
    """Lowercased repo -> project dict, tagged with its category id."""
    out = {}
    for c in cats:
        for p in c["projects"]:
            p["category"] = c["id"]
            out[p.get("repo", "").lower()] = p
    return out


def to_markdown(cats, sources, used=None):
    used = used or {}
    out = ["# Open-Source Projects & Alternatives", "", "_Generated from `data/` — do not edit._", ""]
    for c in cats:
        out += [f"## {c['title']}", "", "| Project | Alternative to / Purpose | Tags | Status | Blueprints |", "| --- | --- | --- | --- | --- |"]
        for p in c["projects"]:
            what = ", ".join(p.get("replaces", [])) or p.get("purpose", "")
            bps = ", ".join(f"[{blueprints.cell(t)}](blueprints/{i}.md)" for i, t in used.get(p.get("repo", "").lower(), []))
            tags = ", ".join(p.get("tags") or [])
            out.append(f"| [{p['name']}]({p['url']}) | {what} | {tags} | {p['status']} | {bps} |")
        out.append("")
    out += [f"## {sources['title']}", ""]
    for s in sources["sources"]:
        api = f" ([API]({s['api']}))" if s.get("api") else ""
        out.append(f"- [{s['name']}]({s['url']}){api}")
    return "\n".join(out) + "\n"


def run(data, dist):
    """Validate data/ and write dist/. Returns a process exit code."""
    cats, errors = load_categories(data)
    caps, cap_errors = load_capabilities(data / "capabilities.yaml")
    cap_ids = {c["id"] for c in caps}
    errors += cap_errors + check_project_capabilities(cats, cap_ids) + check_project_limits(cats)
    projects = projects_by_repo(cats)
    bps, bp_errors = blueprints.load_blueprints(data / "blueprints")
    v_errors, warnings = blueprints.validate(bps, cap_ids, projects)
    errors += bp_errors + v_errors
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    sources = load(data / "sources.yaml")
    titles = {b["id"]: b["title"] for b in bps}
    used = {repo: [(i, titles[i]) for i in ids] for repo, ids in blueprints.usage(bps).items()}
    out_dir = dist / "blueprints"
    out_dir.mkdir(parents=True, exist_ok=True)
    keep = set()
    for b in bps:
        path = out_dir / f"{b['id']}.md"
        path.write_text(blueprints.render(b, projects) + "\n", encoding="utf-8")
        keep.add(path.name)
    for stale in out_dir.glob("*.md"):
        if stale.name not in keep:
            stale.unlink()
    (dist / "BLUEPRINTS.md").write_text(blueprints.index(bps, caps, projects), encoding="utf-8")
    catalog = {"categories": cats, "capabilities": caps, "blueprints": bps, "sources": sources["sources"]}
    (dist / "catalog.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    (dist / "CATALOG.md").write_text(to_markdown(cats, sources, used), encoding="utf-8")
    n = sum(len(c["projects"]) for c in cats)
    print(f"{n} projects in {len(cats)} categories, {len(bps)} blueprints -> {dist.name}/")
    return 0


def main():
    sys.exit(run(DATA, DIST))


if __name__ == "__main__":
    main()
