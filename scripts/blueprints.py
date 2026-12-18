"""Blueprints: reusable recipes that combine catalog projects by role.

Pure functions used by build.py: load, validate, render.
"""

from pathlib import Path

import yaml

DOMAINS = ("business", "content", "software", "products", "research", "agents")
STATUSES = ("draft", "reviewed", "tried")
EXECUTORS = ("human", "tool", "agent", "small-model")
WRAPPER_FITS = ("none", "cli", "api", "mcp")
REQUIRED = ("title", "domain", "status", "summary", "roles", "steps")


def load_blueprints(directory: Path):
    """Return (blueprints sorted by id, errors). A missing dir is an empty library."""
    if not directory.exists():
        return [], []
    bps, errors = [], []
    for path in sorted(directory.glob("*.yaml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(doc, dict):
            errors.append(f"{path.name}: not a mapping")
            continue
        doc["id"] = path.stem
        bps.append(doc)
    return bps, errors


def _enum(errors, where, field, value, allowed):
    if value not in allowed:
        errors.append(f"{where}: bad {field} '{value}' (expected one of: {', '.join(allowed)})")


def validate(bps, cap_ids, projects):
    """Return (errors, warnings) for all blueprints against roles and catalog."""
    errors, warnings = [], []
    ids = {b["id"] for b in bps}
    for b in bps:
        w = f"{b['id']}.yaml"
        for field in REQUIRED:
            if not b.get(field):
                errors.append(f"{w}: missing '{field}'")
        roles = b.get("roles") or []
        steps = b.get("steps") or []
        if b.get("domain"):
            _enum(errors, w, "domain", b["domain"], DOMAINS)
        if b.get("status"):
            _enum(errors, w, "status", b["status"], STATUSES)
        if b.get("wrapper"):
            _enum(errors, w, "wrapper.fit", b["wrapper"].get("fit"), WRAPPER_FITS)
        if len(steps) < 2:
            errors.append(f"{w}: needs at least 2 steps")

        declared = set()
        for r in roles:
            role = r.get("role")
            if role not in cap_ids:
                errors.append(f"{w}: unknown role '{role}'")
            if role in declared:
                errors.append(f"{w}: duplicate role '{role}'")
            declared.add(role)
            for repo in r.get("candidates") or []:
                p = projects.get(str(repo).lower())
                if p is None:
                    errors.append(f"{w}: candidate {repo} for '{role}' is not in catalog")
                elif p.get("status") == "dropped":
                    errors.append(f"{w}: candidate {repo} is dropped")
                elif role not in (p.get("capabilities") or []):
                    warnings.append(f"{w}: {repo} is a candidate for '{role}' but lacks that capability")

        step_ids = set()
        for s in steps:
            sid = s.get("id")
            if not sid:
                errors.append(f"{w}: step missing 'id'")
            elif sid in step_ids:
                errors.append(f"{w}: duplicate step id '{sid}'")
            step_ids.add(sid)
            _enum(errors, f"{w}: step {sid}", "executor", s.get("executor"), EXECUTORS)
            for role in s.get("roles") or []:
                if role not in declared:
                    errors.append(f"{w}: step {sid} uses role '{role}' not declared in roles")

        for rel in b.get("related") or []:
            if rel not in ids:
                errors.append(f"{w}: related blueprint '{rel}' does not exist")
    return errors, warnings
