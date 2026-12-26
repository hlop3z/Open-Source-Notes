# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Collect new repo candidates not already in data/. Prints JSON to stdout.

Sources: GitHub Trending (daily + weekly), `gh search repos` queries from
data/sources.yaml, and Trendshift weekly trending if TRENDSHIFT_TOKEN is set.
Requires the `gh` CLI, logged in.

Each candidate carries `flags`: problems worth a closer look (stale, license,
fork, tiny). They are hints only; nothing is dropped or edited because of them.
--check-catalog runs the same checks over every project in data/projects/ except
dropped ones. License flags are skipped where `notes` already has "License:".

Usage: uv run scripts/discover.py [--limit 40]
       uv run scripts/discover.py --check-catalog
"""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
STALE_DAYS = 180
TINY_KB = 50
UA = {"User-Agent": "open-source-notes-discover"}


def load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else None


def known_repos():
    """Repos already catalogued or already reviewed and skipped (lowercase)."""
    repos = set()
    for path in (DATA / "projects").glob("*.yaml"):
        repos |= {p["repo"].lower() for p in load(path)["projects"]}
    repos |= {s["repo"].lower() for s in (load(DATA / "seen.yaml") or {}).get("seen") or []}
    return repos


def fetch(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def gh(*args):
    out = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8")
    return json.loads(out.stdout) if out.returncode == 0 and out.stdout.strip() else None


def from_github_trending():
    found = {}
    for since in ("daily", "weekly"):
        html = fetch(f"https://github.com/trending?since={since}")
        for repo in re.findall(r'href="/([\w.-]+/[\w.-]+)/stargazers"', html):
            found.setdefault(repo, f"GitHub Trending ({since})")
    return found


def from_searches(queries):
    found = {}
    for q in queries:
        query = q.replace("{since}", (date.today() - timedelta(days=90)).isoformat())
        for r in gh("search", "repos", *query.split(), "--sort", "stars", "--limit", "15", "--json", "fullName") or []:
            found.setdefault(r["fullName"], f"search: {q}")
    return found


def from_trendshift():
    token = os.environ.get("TRENDSHIFT_TOKEN")
    if not token:
        return {}
    data = json.loads(fetch("https://api.trendshift.io/v1/trending/weekly", {"Authorization": f"Bearer {token}"}))
    items = data.get("items") or data.get("data") or []
    return {i["full_name"]: "Trendshift (weekly)" for i in items if i.get("full_name")}


def metadata(repo):
    r = gh("api", f"repos/{repo}")
    if not r:
        return None
    return {
        "repo": r["full_name"],
        "description": r.get("description"),
        "stars": r["stargazers_count"],
        "license": (r.get("license") or {}).get("spdx_id"),
        "language": r.get("language"),
        "topics": r.get("topics", []),
        "created": r["created_at"][:10],
        "pushed": r["pushed_at"][:10],
        "archived": r["archived"],
        "fork": r["fork"],
        "size_kb": r["size"],
    }


def flags(m, today):
    """Problems visible in a repo's metadata, as short phrases."""
    out = []
    if m["archived"]:
        out.append("archived")
    if m["fork"]:
        out.append("fork")
    if (today - date.fromisoformat(m["pushed"])).days > STALE_DAYS:
        out.append(f"stale: last push {m['pushed']}")
    if not m["license"]:
        out.append("no license detected")
    elif m["license"] == "NOASSERTION":
        out.append("license not recognized by GitHub")
    if m["size_kb"] < TINY_KB:
        out.append(f"tiny: {m['size_kb']} KB")
    return out


def check_catalog(today):
    """Return (number checked, flagged entries) for all projects not dropped."""
    projects = [
        ({"name": p["name"], "repo": p["repo"], "category": path.stem}, "License:" in str(p.get("notes")))
        for path in sorted((DATA / "projects").glob("*.yaml"))
        for p in load(path)["projects"]
        if p.get("status") != "dropped"
    ]
    with ThreadPoolExecutor(8) as pool:
        metas = list(pool.map(metadata, [p["repo"] for p, _ in projects]))
    flagged = []
    for (p, license_noted), m in zip(projects, metas):
        if m is None:
            found = ["lookup failed (deleted, private or API error)"]
        else:
            found = [f for f in flags(m, today) if not (license_noted and "license" in f)]
            if m["repo"].lower() != p["repo"].lower():
                found.insert(0, f"moved to {m['repo']}")
        if found:
            flagged.append({**p, "flags": found})
    return len(projects), flagged


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=40, help="max candidates to return")
    ap.add_argument("--check-catalog", action="store_true", help="flag problems in catalog projects")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to cp1252

    if args.check_catalog:
        checked, flagged = check_catalog(date.today())
        print(json.dumps(flagged, indent=2, ensure_ascii=False))
        print(f"{len(flagged)} of {checked} projects flagged", file=sys.stderr)
        return

    queries = (load(DATA / "sources.yaml") or {}).get("searches") or []
    found = {**from_trendshift(), **from_searches(queries), **from_github_trending()}
    known = known_repos()
    new = {repo: via for repo, via in found.items() if repo.lower() not in known}

    with ThreadPoolExecutor(8) as pool:
        metas = list(pool.map(metadata, new))
    candidates = [
        {**m, "via": new[repo], "flags": flags(m, date.today())}
        for repo, m in zip(new, metas)
        if m and not m["archived"] and not m["fork"] and m["repo"].lower() not in known
    ]
    candidates.sort(key=lambda c: c["stars"], reverse=True)
    print(json.dumps(candidates[: args.limit], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
