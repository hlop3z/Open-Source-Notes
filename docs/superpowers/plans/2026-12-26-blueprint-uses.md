# Blueprint Uses Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Label blueprints by intended use and show known license limits that affect those uses.

**Architecture:** `scripts/blueprints.py` validates and renders `uses`; it also owns the use vocabulary. `scripts/build.py` validates project `limits` alongside project capabilities.

**Tech Stack:** Python 3.11, PyYAML, pytest via uv.

**Spec:** docs/superpowers/specs/2026-12-26-blueprint-uses-design.md

## Global Constraints

- `USES = ("commercial", "internal", "personal")`, always rendered in that order.
- Limits produce warnings, never build errors. No project is ever called safe.
- `domain` and its grouping do not change.

## Review Focus

- `uses: commercial` (string, not list): a clear error, not one error per letter.
- `limits` not a mapping: a clear error, no crash, including in blueprint validation.
- Unhashable or repeated values in `uses`: an error, no crash.
- A project that fills two roles in one blueprint: its limit is listed once.
- A role with no candidates: remains a gap, no limit warning.

## Task 1: Validate and render

**Files:** `scripts/blueprints.py`, `scripts/build.py`, `tests/test_uses.py`; fixtures in existing tests gain `uses`.

**Interfaces:**
- `blueprints.USES`
- `blueprints.validate(bps, cap_ids, projects)`: also checks `uses`, adds the all-candidates-limited warning
- `build.check_project_limits(cats) -> list[str]`
- `blueprints.render` adds `**Uses:**` to the header and `### License limits` below the roles table
- `blueprints.index` adds `## By use` above the domain sections

- [x] Write `tests/test_uses.py` covering the spec's errors, warning and output, plus every Review Focus line; run it and see it fail.
- [x] Implement; full suite passes.

## Task 2: Data and docs

**Files:** six blueprints, the limited projects in `data/projects/`, both schema references, `/draft-blueprint` skill, README, `dist/`.

- [x] Apply the spec's label and limit tables exactly; add Stalwart's license note.
- [x] `uv run scripts/build.py` exits 0 with no warnings; each blueprint appears under its uses; full suite passes.
- [x] Commit and push to `main`.
