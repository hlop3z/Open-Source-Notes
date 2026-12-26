"""Blueprints: reusable recipes that combine catalog projects by role.

Pure functions used by build.py: load, validate, render.
"""

from pathlib import Path

import yaml

DOMAINS = ("business", "content", "software", "products", "research", "agents")
USES = ("commercial", "internal", "personal")
STATUSES = ("draft", "reviewed", "tried")
EXECUTORS = ("human", "tool", "agent", "small-model")
WRAPPER_FITS = ("none", "cli", "api", "mcp")
REQUIRED = ("title", "domain", "uses", "status", "summary", "roles", "steps")


def load_blueprints(directory: Path):
    """Return (blueprints sorted by id, errors). A missing dir is an empty library."""
    if not directory.exists():
        return [], []
    bps, errors = [], []
    for path in sorted(directory.glob("*.yaml")):
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as e:
            errors.append(f"{path.name}: invalid YAML: {e}")
            continue
        if not isinstance(doc, dict):
            errors.append(f"{path.name}: not a mapping")
            continue
        doc["id"] = path.stem
        bps.append(doc)
    return bps, errors


def _enum(errors, where, field, value, allowed):
    if value not in allowed:
        errors.append(f"{where}: bad {field} '{value}' (expected one of: {', '.join(allowed)})")


def _list(errors, w, name, value):
    """The value as a list; anything else (except absent) is an error."""
    if value is None:
        return []
    if not isinstance(value, list):
        errors.append(f"{w}: '{name}' must be a list")
        return []
    return value


def _mappings(errors, w, name, value):
    """Only the mapping items of a list field; each non-mapping is an error."""
    good = []
    for i, item in enumerate(_list(errors, w, name, value)):
        if isinstance(item, dict):
            good.append(item)
        else:
            errors.append(f"{w}: {name}[{i}] must be a mapping")
    return good


def limits_for(project, uses):
    """The project's known license limits that affect `uses`, as {use: reason}."""
    limits = (project or {}).get("limits")
    return {u: limits[u] for u in USES if u in uses and u in limits} if isinstance(limits, dict) else {}


def validate(bps, cap_ids, projects):
    """Return (errors, warnings) for all blueprints against roles and catalog."""
    errors, warnings = [], []
    ids = {b["id"] for b in bps}
    for b in bps:
        w = f"{b['id']}.yaml"
        for field in REQUIRED:
            if not b.get(field):
                errors.append(f"{w}: missing '{field}'")
        roles = _mappings(errors, w, "roles", b.get("roles"))
        steps = _mappings(errors, w, "steps", b.get("steps"))
        _mappings(errors, w, "parameters", b.get("parameters"))
        _mappings(errors, w, "variants", b.get("variants"))
        for field in ("inputs", "outputs", "risks"):
            _list(errors, w, field, b.get(field))
        if b.get("wrapper") is not None and not isinstance(b["wrapper"], dict):
            errors.append(f"{w}: 'wrapper' must be a mapping")
        if b.get("domain"):
            _enum(errors, w, "domain", b["domain"], DOMAINS)
        uses = _list(errors, w, "uses", b.get("uses"))
        for i, use in enumerate(uses):
            _enum(errors, w, "uses", use, USES)
            if use in uses[:i]:
                errors.append(f"{w}: duplicate use '{use}'")
        if b.get("status"):
            _enum(errors, w, "status", b["status"], STATUSES)
        if isinstance(b.get("wrapper"), dict):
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
            candidates = _list(errors, w, f"{role}.candidates", r.get("candidates"))
            for use in USES:
                if use in uses and candidates and all(
                        limits_for(projects.get(str(c).lower()), [use]) for c in candidates):
                    warnings.append(f"{w}: every candidate for '{role}' has a license limit for {use} use")
            for repo in candidates:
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
            _list(errors, w, f"step {sid}.in", s.get("in"))
            _list(errors, w, f"step {sid}.out", s.get("out"))
            for role in _list(errors, w, f"step {sid}.roles", s.get("roles")):
                if role not in declared:
                    errors.append(f"{w}: step {sid} uses role '{role}' not declared in roles")

        for rel in _list(errors, w, "related", b.get("related")):
            if rel not in ids:
                errors.append(f"{w}: related blueprint '{rel}' does not exist")
    return errors, warnings


def _norm(s):
    return str(s).strip().lower()


def cell(text):
    """Text safe inside a Markdown table cell."""
    return str(text).replace("|", "\\|")


def _label(text):
    return str(text).replace('"', "'")


def mermaid(steps):
    """Flowchart with an edge A --> B when an `out` of A matches an `in` of B."""
    # Node ids are generated (s1, s2, ...) so step ids never collide with
    # Mermaid keywords like `end` or contain characters Mermaid rejects.
    lines = ["```mermaid", "flowchart TD"]
    for n, s in enumerate(steps, 1):
        lines.append(f'    s{n}["{_label(s.get("name", s["id"]))}"]')
    for i, a in enumerate(steps, 1):
        outs = {_norm(x) for x in a.get("out") or []}
        for j, b in enumerate(steps, 1):
            if i != j and outs & {_norm(x) for x in b.get("in") or []}:
                lines.append(f"    s{i} --> s{j}")
    lines.append("```")
    return "\n".join(lines)


def _project_link(repo, projects):
    p = projects.get(str(repo).lower())
    if p is None:
        return str(repo)
    link = f"[{p['name']}]({p['url']})"
    return link + " (unreviewed)" if p.get("status") == "candidate" else link


def _bullets(items):
    return [f"- {i}" for i in items]


def _license_limits(b, projects):
    """One line per candidate and affected use, each candidate once."""
    repos = dict.fromkeys(str(c).lower() for r in b["roles"] for c in r.get("candidates") or [])
    return [f"- [{projects[c]['name']}]({projects[c]['url']}) — {use}: {why}"
            for c in repos for use, why in limits_for(projects.get(c), b["uses"]).items()]


def _by_use(bps):
    out = ["## By use", "",
           "_Blueprint pages list known license limits. No limit listed means none is known, "
           "not that its license was cleared._", ""]
    for use in USES:
        group = [b for b in bps if use in b["uses"]]
        if group:
            out += [f"**{use.capitalize()}**", ""]
            out += [f"- [{b['title']}](blueprints/{b['id']}.md)" for b in group] + [""]
    return out


def render(b, projects):
    """One blueprint as Markdown; sections whose field is absent are omitted."""
    out = [f"# {b['title']}", "", f"**Domain:** {b['domain']} · **Uses:** {', '.join(u for u in USES if u in b['uses'])} · **Status:** {b['status']}", "",
           str(b["summary"]).strip(), ""]
    if b.get("when_to_use"):
        out += ["## When to use", "", str(b["when_to_use"]).strip(), ""]
    if b.get("parameters"):
        out += ["## Parameters", ""]
        out += [f"- `{p['name']}`: {p.get('description', '')}" for p in b["parameters"]] + [""]
    if b.get("inputs") or b.get("outputs"):
        out += ["## Inputs and outputs", ""]
        if b.get("inputs"):
            out.append(f"- **In:** {', '.join(b['inputs'])}")
        if b.get("outputs"):
            out.append(f"- **Out:** {', '.join(b['outputs'])}")
        out.append("")
    out += ["## Roles", "", "| Role | Why | Candidates | Required |", "| --- | --- | --- | --- |"]
    for r in b["roles"]:
        cands = ", ".join(_project_link(c, projects) for c in r.get("candidates") or []) or "_gap: none in catalog_"
        req = "yes" if r.get("required") else "no"
        out.append(f"| `{r['role']}` | {cell(str(r.get('why', '')).strip())} | {cands} | {req} |")
    limits = _license_limits(b, projects)
    if limits:
        out += ["", "### License limits", "", *limits]
    out += ["", "## Flow", "", mermaid(b["steps"]), "", "## Steps", ""]
    for n, s in enumerate(b["steps"], 1):
        meta = " · ".join(x for x in [s.get("executor", ""), ", ".join(f"`{r}`" for r in s.get("roles") or [])] if x)
        out.append(f"{n}. **{s.get('name', s['id'])}** · {meta}")
        if s.get("does"):
            out.append(f"   {str(s['does']).strip()}")
        if s.get("in") or s.get("out"):
            out.append(f"   _{', '.join(s.get('in') or ['—'])} → {', '.join(s.get('out') or ['—'])}_")
        out.append("")
    if b.get("variants"):
        out += ["## Variants", ""] + [f"- **{v['name']}:** {str(v.get('changes', '')).strip()}" for v in b["variants"]] + [""]
    if b.get("wrapper"):
        w = b["wrapper"]
        out += ["## Wrapper", "", f"**Fit:** {w.get('fit')}", ""]
        if w.get("sketch"):
            out += [str(w["sketch"]).strip(), ""]
    if b.get("risks"):
        out += ["## Risks", ""] + _bullets(b["risks"]) + [""]
    if b.get("related"):
        out += ["## Related", ""] + [f"- [{r}](./{r}.md)" for r in b["related"]] + [""]
    if b.get("notes"):
        out += ["## Notes", "", str(b["notes"]).strip(), ""]
    return "\n".join(out)


def usage(bps):
    """Lowercased repo -> sorted ids of blueprints that cite it."""
    out = {}
    for b in bps:
        for r in b.get("roles") or []:
            for c in r.get("candidates") or []:
                out.setdefault(str(c).lower(), set()).add(b["id"])
    return {k: sorted(v) for k, v in out.items()}


def _first_sentence(text):
    text = " ".join(str(text).split())
    return text.split(". ")[0].rstrip(".") + "."


def index(bps, caps, projects):
    """BLUEPRINTS.md: blueprints by use and domain, role coverage, and gaps."""
    out = ["# Blueprints", "", "_Generated from `data/blueprints/` — do not edit._", ""]
    if bps:
        out += _by_use(bps)
    for d in DOMAINS:
        group = [b for b in bps if b.get("domain") == d]
        if group:
            out += [f"## {d.capitalize()}", ""]
            out += [f"- [{b['title']}](blueprints/{b['id']}.md) — {b['status']} — {_first_sentence(b['summary'])}" for b in group]
            out.append("")
    by_role = {}
    for p in projects.values():
        for c in p.get("capabilities") or []:
            by_role.setdefault(c, []).append(f"[{p['name']}]({p['url']})")
    used_in = {}
    for b in bps:
        for r in b.get("roles") or []:
            used_in.setdefault(r["role"], []).append(b["id"])
    out += ["## Coverage", "", "| Role | Projects | Used in |", "| --- | --- | --- |"]
    for c in caps:
        out.append(f"| `{c['id']}` {cell(c['title'])} | {', '.join(by_role.get(c['id'], [])) or '—'} "
                   f"| {', '.join(sorted(set(used_in.get(c['id'], [])))) or '—'} |")
    gaps = [f"- `{c['id']}`: no catalog project has this role" for c in caps if c["id"] not in by_role]
    gaps += [f"- {b['id']}: {r['role']} (required, no candidates)"
             for b in bps for r in b.get("roles") or [] if r.get("required") and not r.get("candidates")]
    out += ["", "## Gaps", ""] + (gaps or ["None."]) + [""]
    return "\n".join(out)
