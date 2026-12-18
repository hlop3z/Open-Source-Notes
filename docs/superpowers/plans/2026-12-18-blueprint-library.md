# Blueprint Library Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a role vocabulary, role tags on catalog projects, structured blueprint YAML, build-time validation and Markdown rendering, six seed blueprints, and a `draft-blueprint` authoring skill.

**Architecture:** Blueprint logic lives in a new `scripts/blueprints.py` module (pure functions: validate, render). `scripts/build.py` loads data, calls it, and writes `dist/`. Tests import both modules directly.

**Tech Stack:** Python ≥3.11, pyyaml, pytest (run via `uv run --with pytest --with pyyaml pytest`).

**Spec:** `docs/superpowers/specs/2026-12-18-blueprint-library-design.md`

## Global Constraints

- No new runtime deps beyond `pyyaml`; pytest is test-only via `uv run --with`.
- `build.py` keeps collecting all errors and exiting non-zero with them printed together.
- Domains: `business | content | software | products | research | agents`.
- Blueprint statuses: `draft | reviewed | tried`. Executors: `human | tool | agent | small-model`. Wrapper fit: `none | cli | api | mcp`.
- Blueprint required fields: `title`, `domain`, `status`, `summary`, `roles` (≥1), `steps` (≥2).
- Candidate repos must be in the catalog (case-insensitive); `dropped` projects are fatal; `candidate` projects are allowed and marked in rendered output.
- Never cite repos outside the catalog; never change a project's `status`.
- Don't reformat existing catalog entries; only append `capabilities:` lines.

## Review Focus

- Blueprint file with a missing/empty `steps` or `roles` key (or a YAML file that's empty) → clear error naming the file, not a Python traceback. (Task 2 test `test_empty_blueprint_file_reports_error`)
- Repo reference differing only in case (`Firecrawl/Firecrawl`) → accepted. (Task 2 test `test_candidate_repo_case_insensitive`)
- A step whose `in` matches no earlier `out` (external input) or a cycle → Mermaid still renders, no crash. (Task 3 test `test_mermaid_external_inputs_and_cycle`)
- A blueprint is deleted → its stale `dist/blueprints/<id>.md` disappears on next build. (Task 3 test `test_stale_rendered_files_removed`)
- No `data/blueprints/` dir or no capabilities file → build still succeeds with empty library. (Task 1 test `test_missing_capabilities_file_is_empty_vocab`, Task 3 test `test_build_with_no_blueprints`)

---

### Task 1: Capability vocabulary and project tags

**Files:**
- Create: `data/capabilities.yaml` (starts with `title: Capabilities` and `capabilities: []`; Task 4 fills it)
- Create: `tests/conftest.py` (adds `scripts/` to `sys.path`)
- Create: `tests/test_capabilities.py`
- Modify: `scripts/build.py`
- Modify: `data/_schema.yaml` (document `capabilities: [role-id]` on projects)

**Interfaces:**
- Produces: `build.load_capabilities(path: Path) -> tuple[list[dict], list[str]]` returning (capabilities, errors). Each cap is `{"id", "title", "description"}`. Missing file → `([], [])`. Errors: duplicate id, missing `id`/`title`, id not kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`).
- Produces: `build.check_project_capabilities(cats: list[dict], cap_ids: set[str]) -> list[str]`: one error per unknown capability, formatted `"{file}.yaml: {name}: unknown capability '{id}'"`.
- Produces: `build.projects_by_repo(cats) -> dict[str, dict]`, keyed by lowercased repo, each project dict gaining `"category": cat_id`.

- [ ] **Step 1: Write failing tests** in `tests/test_capabilities.py`:
  - `test_load_capabilities_ok`: write tmp yaml with two caps; assert 2 returned, no errors.
  - `test_duplicate_capability_id_errors`: assert an error contains `"duplicate"`.
  - `test_bad_capability_id_errors`: id `"Web Scraper"` → error contains `"kebab"`.
  - `test_missing_capabilities_file_is_empty_vocab`: nonexistent path → `([], [])`.
  - `test_unknown_project_capability`: cats `[{"id":"dev","projects":[{"name":"n8n","capabilities":["nope"]}]}]`, cap_ids `{"workflow-engine"}` → `["dev.yaml: n8n: unknown capability 'nope'"]`.
- [ ] **Step 2: Run** `uv run --with pytest --with pyyaml pytest tests -q` → FAIL (functions missing).
- [ ] **Step 3: Implement** the three functions in `build.py`; wire into `main()` so capability errors join the existing error list.
- [ ] **Step 4: Run** tests → PASS; `uv run scripts/build.py` → still prints `N projects in 11 categories -> dist/`.
- [ ] **Step 5: Commit** `feat: add capability vocabulary and project capability tags`.

### Task 2: Blueprint validation

**Files:**
- Create: `scripts/blueprints.py`
- Create: `tests/test_blueprints_validate.py`
- Create: `data/_blueprint_schema.yaml` (reference only, not loaded: the spec §3 example shape with comments)

**Interfaces:**
- Consumes: `projects_by_repo` dict from Task 1 (lowercase repo → project with `status`, `name`, `url`, `category`, `capabilities`).
- Produces: constants `DOMAINS`, `STATUSES`, `EXECUTORS`, `WRAPPER_FITS` (tuples, in the order listed in Global Constraints).
- Produces: `blueprints.load_blueprints(dir: Path) -> tuple[list[dict], list[str]]`: each bp gets `"id"` = file stem; sorted by id; missing dir → `([], [])`; empty/non-mapping file → error `"{id}.yaml: not a mapping"`.
- Produces: `blueprints.validate(bps: list[dict], cap_ids: set[str], projects: dict[str, dict]) -> tuple[list[str], list[str]]` returning (errors, warnings). Error strings are prefixed `"{id}.yaml: "`.

Checks (errors): required fields; `roles` ≥1 and `steps` ≥2; enum values valid (`wrapper.fit` only if `wrapper` present; `executor` required per step); each `roles[].role` in `cap_ids`; duplicate role in a blueprint; each step has unique `id`, and each `steps[].roles` value declared in the blueprint's `roles`; each candidate repo in `projects` (lowercased); candidate with status `dropped`; `related` ids exist among loaded bps. Warning: candidate project's `capabilities` lacks that role → `"{id}.yaml: {repo} is a candidate for '{role}' but lacks that capability"`.

- [ ] **Step 1: Write failing tests** using a `valid_bp()` fixture (2 roles, 2 steps, one candidate per role) and a small `projects` dict:
  - `test_valid_blueprint_passes` → `([], [])`.
  - `test_missing_required_field` (drop `summary`) → error contains `"missing 'summary'"`.
  - `test_too_few_steps` → error contains `"at least 2 steps"`.
  - `test_bad_domain` / `test_bad_executor` / `test_bad_wrapper_fit` → error names the bad value.
  - `test_unknown_role`, `test_step_role_not_declared`, `test_duplicate_step_id`.
  - `test_candidate_not_in_catalog` → error contains `"not in catalog"`.
  - `test_candidate_repo_case_insensitive` (`Firecrawl/Firecrawl`) → no error.
  - `test_dropped_candidate_errors` → error contains `"dropped"`.
  - `test_candidate_status_allowed` (status `candidate`) → no error.
  - `test_empty_candidates_allowed` → no error (gap).
  - `test_unknown_related` → error.
  - `test_missing_capability_warns` → one warning, no errors.
  - `test_empty_blueprint_file_reports_error` (empty file in tmp dir via `load_blueprints`) → `"x.yaml: not a mapping"`.
- [ ] **Step 2: Run** tests → FAIL.
- [ ] **Step 3: Implement** `load_blueprints` and `validate`.
- [ ] **Step 4: Run** tests → PASS.
- [ ] **Step 5: Commit** `feat: validate blueprint YAML against catalog and roles`.

### Task 3: Rendering and build integration

**Files:**
- Modify: `scripts/blueprints.py`
- Modify: `scripts/build.py`
- Create: `tests/test_blueprints_render.py`

**Interfaces:**
- Consumes: Task 1 `load_capabilities`, `projects_by_repo`; Task 2 `load_blueprints`, `validate`.
- Produces: `blueprints.mermaid(steps: list[dict]) -> str`: a ```` ```mermaid ```` block starting `flowchart TD`; node per step `{id}["{name}"]`; edge `A --> B` when any `out` of A equals (case-insensitive, stripped) any `in` of B and A ≠ B. No dedupe needed beyond one edge per pair.
- Produces: `blueprints.render(bp: dict, projects: dict) -> str`: Markdown with `# {title}`, a line `**Domain:** … · **Status:** …`, then sections in order: summary, When to use, Parameters, Inputs/Outputs, Roles (table `Role | Why | Candidates | Required`; candidate rendered `[name](url)`, suffixed ` (unreviewed)` when status is `candidate`; empty candidates → `_gap: none in catalog_`), Flow (mermaid), Steps (numbered: `**name** · executor · roles` then `does` then `in → out`), Variants, Wrapper, Risks, Related (links `./{id}.md`), Notes. Omit sections whose field is absent.
- Produces: `blueprints.index(bps, caps, projects) -> str`: `# Blueprints`, sections per domain in `DOMAINS` order (skip empty) listing `- [title](blueprints/{id}.md) — status — first sentence of summary`; then `## Coverage` table `Role | Projects | Used in`; then `## Gaps` listing roles with no tagged project and `{bp id}: {role}` for required roles with empty candidates.
- Produces: `blueprints.usage(bps) -> dict[str, list[str]]`: lowercase repo → sorted blueprint ids citing it.
- build.py: write `dist/blueprints/{id}.md` (delete `dist/blueprints/*.md` not regenerated), `dist/BLUEPRINTS.md`, add `capabilities` and `blueprints` keys to `catalog.json`, add a `Blueprints` column to `CATALOG.md` rows (links `blueprints/{id}.md`, empty if none). Print warnings to stderr; summary line becomes `N projects in M categories, K blueprints -> dist/`.

- [ ] **Step 1: Write failing tests:**
  - `test_mermaid_edges`: steps a(out x) → b(in x, out y) → c(in Y) → assert `"a --> b"` and `"b --> c"` in output.
  - `test_mermaid_external_inputs_and_cycle`: step with unmatched `in`, plus two steps feeding each other → no exception, both edges present.
  - `test_render_marks_unreviewed_and_gap`: candidate status → `"(unreviewed)"` present; empty candidates → `"_gap: none in catalog_"`.
  - `test_render_omits_absent_sections`: no `variants` → `"## Variants"` absent.
  - `test_index_lists_gaps`: role with no tagged project appears under `## Gaps`.
  - `test_usage_reverse_index`.
  - `test_stale_rendered_files_removed` and `test_build_with_no_blueprints`: refactor `build.main()` to `build.run(data: Path, dist: Path) -> int` (returns exit code; `main()` calls it with `DATA, DIST`), run it against a tmp copy of a minimal data dir.
- [ ] **Step 2: Run** tests → FAIL.
- [ ] **Step 3: Implement** the functions and build wiring.
- [ ] **Step 4: Run** tests → PASS; `uv run scripts/build.py` → succeeds, `dist/BLUEPRINTS.md` exists with zero blueprints.
- [ ] **Step 5: Commit** `feat: render blueprints, index and coverage into dist`.

### Task 4: Seed vocabulary, tags and six blueprints

**Files:**
- Modify: `data/capabilities.yaml`
- Modify: `data/projects/*.yaml` (append `capabilities:` to projects used)
- Create: `data/blueprints/lead-generation-pipeline.yaml`, `content-research-to-publish.yaml`, `self-hosted-saas-foundation.yaml`, `private-document-ai-service.yaml`, `opportunity-scan-and-validation.yaml`, `repo-scout-minibot.yaml`

**Interfaces:**
- Consumes: schema from Task 2; build from Task 3.

Content per spec §6 table. Each blueprint: parameters ≥2, every step has `in`/`out`, ≥1 step with `executor: small-model` or `agent` in at least four of the six, `wrapper` filled (`none` allowed), `related` links where natural. `self-hosted-saas-foundation` has required role `identity` with `candidates: []` and `notes` naming Zitadel as the missing project. Roles coarse (aim 30–40 total); reuse across blueprints (`workflow-engine`, `llm-gateway`, `local-llm-runtime`, `web-crawler` should each appear in ≥2).

- [ ] **Step 1:** Write vocabulary and blueprints; tag every cited project with the role(s) it's a candidate for.
- [ ] **Step 2: Run** `uv run scripts/build.py` → exit 0, no warnings, prints `6 blueprints`.
- [ ] **Step 3: Check** `dist/BLUEPRINTS.md` Gaps lists `identity`; open two rendered blueprints and confirm the Mermaid flow is connected (no orphan steps except deliberate starts).
- [ ] **Step 4: Run** full tests → PASS.
- [ ] **Step 5: Commit** `feat: seed capability vocabulary and six blueprints`.

### Task 5: Authoring skill and README

**Files:**
- Create: `.claude/skills/draft-blueprint/SKILL.md` (frontmatter `name: draft-blueprint`, description with the triggers from spec §5; body = spec §5 steps + quality bar, in the style of `discover-projects/SKILL.md`)
- Modify: `README.md` (add `## Blueprints` section after "Core Objectives": what they are, `data/blueprints/`, `/draft-blueprint`, link `dist/BLUEPRINTS.md`, `uv run scripts/build.py`)

- [ ] **Step 1:** Write both.
- [ ] **Step 2: Run** `uv run scripts/build.py` and tests → PASS (sanity).
- [ ] **Step 3: Commit** `docs: add draft-blueprint skill and README section`.
