# Blueprint Library: Design

Date: 2026-12-18
Status: draft, awaiting approval

## Intent

The catalog (`data/projects/*.yaml`, ~260 open-source projects) currently answers
"what tools exist?". The blueprint library makes it answer "what can I build or
automate by combining them, and how?".

A **blueprint** is a reusable, adaptable recipe for getting a kind of job done
by combining catalog projects: a lead-generation pipeline, a content workflow, a
SaaS foundation, an idea-validation process, a small specialist bot that extends
a larger agent. Blueprints are templates, not plans for one business: they name
the **roles** a solution needs (identity provider, workflow engine, scraper,
small LLM), suggest catalog projects that can fill each role, and describe how
the pieces connect step by step. Adapting one means picking among candidates and
filling in parameters.

Blueprints are read by **both humans and agents**: a structured YAML core that an
agent like Claude can apply precisely ("apply the lead-gen blueprint to business
X"), plus prose fields for rationale and trade-offs, rendered to Markdown.

## Goals

- A library of blueprints across six domains: `business`, `content`,
  `software`, `products`, `research`, `agents`.
- Projects are reusable across blueprints: a project can fill roles in many
  blueprints and belongs to many roles, independent of its single category.
- Blueprints reference **roles**, not hard-wired tools, so swapping tools is
  built in and gaps (roles no catalog project fills) become visible.
- Mini-bots (narrow agents, possibly on small models like MiniMind) are a
  first-class kind of step and blueprint, since they extend larger agents.
- Each blueprint records whether a lightweight wrapper (CLI, API, MCP server)
  to coordinate its tools would be worthwhile, as a note only.
- A repeatable way to author new blueprints (a Claude skill) so the library grows.

## Non-goals

- Implementing any blueprint, integration, wrapper, orchestration layer, or
  mini-bot. Blueprints are plans.
- Tagging all ~260 projects with roles up front. Only projects used by
  blueprints get roles now; coverage grows with the library.
- A knowledge graph, query CLI, JSON Schema, or project-to-project relations
  (README's long-term vision; revisit once blueprints show what structure matters).
- Verifying that suggested projects actually interoperate. Blueprints carry a
  `status` (see below) to say how much has been checked.

## Anti-goals (failure even if it "works")

- Blueprints that are catalog lists in disguise: tool lists without steps,
  data flow, inputs and outputs.
- Blueprints tied to one specific business or product instead of parameterized.
- Blueprints that cite projects not in the catalog. A missing tool is a gap to
  record and fill via the catalog, not a free-text mention.
- A role vocabulary that sprawls into near-duplicates (`scraper`, `crawler`,
  `web-scraper`), which defeats role reuse.

## Constraints

- Extend the existing pipeline: YAML in `data/`, Python (`uv run`, `pyyaml`)
  build in `scripts/build.py`, generated output in `dist/`. No new runtime deps.
- `build.py` must keep failing loudly on bad data, as it does today.
- The working tree has uncommitted catalog edits by the user; don't revert or
  reformat them. The user chose: commit their pending catalog work as its own
  commit first, then build on top, committing the blueprint work separately.
- Windows dev environment (paths, CRLF warnings are harmless).

## Approaches considered

- **A. Roles-first, inside the existing pipeline (chosen).** Role vocabulary +
  role tags on projects + structured blueprint YAML + build validation and
  rendering + an authoring skill; seeded with ~6 blueprints. Some upfront tagging
  work, limited to what the seeds use.
- **B. Blueprints only, no roles.** Markdown with frontmatter naming repos.
  Fastest, but tools are hard-wired: no swapping, no role reuse, no gap
  detection; adding roles later means rewriting every blueprint.
- **C. Full knowledge graph.** Projects, roles, blueprints, mini-bot specs,
  relations, JSON Schema, query CLI. Premature before any blueprint exists to
  show which structure matters.

The user picked A: smallest version that makes blueprints reusable and
agent-readable, and it extends the current system rather than adding a parallel one.

## Design

### 1. Role vocabulary: `data/capabilities.yaml`

```yaml
title: Capabilities
capabilities:
  - id: workflow-engine          # kebab-case, unique
    title: Workflow engine
    description: Runs multi-step automations triggered by events or schedules.
  - id: identity
    title: Identity & auth
    description: Users, login, SSO, organizations/tenants.
```

- A role is a *function in a solution*, not a category or tag. Keep it coarse
  enough to have several candidate projects; prefer extending a description over
  adding a near-duplicate id.
- Seed vocabulary: whatever the seed blueprints need (expect ~30–40 roles).

### 2. Projects gain `capabilities`

Optional new field on catalog entries; values must exist in `capabilities.yaml`:

```yaml
  - name: n8n
    repo: n8n-io/n8n
    capabilities: [workflow-engine]
```

`data/_schema.yaml` documents the field. Only projects used by blueprints are
tagged now.

### 3. Blueprints: `data/blueprints/<id>.yaml`

Filename is the id. Shape:

```yaml
title: Outbound lead generation pipeline
domain: business            # business | content | software | products | research | agents
status: draft               # draft (written, unverified) | reviewed (user read it) | tried (someone ran it)
summary: >
  One paragraph: what job this does and the outcome.
when_to_use: >
  Who it's for, situations it fits, and when not to use it.
parameters:                 # what you fill in to adapt it
  - name: target_market
    description: Industry/region/company size to prospect.
  - name: channels
    description: Outreach channels (email, LinkedIn, ...).
inputs: [ideal customer profile, seed list of domains]
outputs: [enriched leads in CRM, outreach drafts]
roles:
  - role: scraper
    why: Collect company and contact info from public sites.
    candidates: [unclecode/crawl4ai, firecrawl/firecrawl]   # catalog repos
    required: true
  - role: identity
    why: ...
    candidates: []          # allowed: a known gap, reported by the build
    required: true
steps:
  - id: collect
    name: Collect prospects
    executor: tool          # human | tool | agent | small-model
    roles: [scraper]
    does: >
      What happens, in enough detail to plan from.
    in: [ideal customer profile]
    out: [raw company list]
  - id: qualify
    name: Score fit
    executor: small-model
    roles: [small-llm]
    does: ...
    in: [raw company list]
    out: [scored leads]
variants:                   # optional alternate shapes of the same workflow
  - name: Fully local
    changes: Swap hosted LLM for Ollama; drop paid enrichment.
wrapper:
  fit: cli                  # none | cli | api | mcp
  sketch: >
    What a thin coordinating wrapper would expose and why it'd help. Note only.
risks: [deliverability, scraping terms of service]
related: [content-research-to-publish]   # other blueprint ids
notes: Free-form rationale and trade-offs.
```

Required fields: `title`, `domain`, `status`, `summary`, `roles` (≥1),
`steps` (≥2). Everything else optional. Steps express data flow through
`in`/`out`; `does` carries the reasoning a human needs.

**Mini-bots** are expressed two ways: a step with `executor: small-model` inside
any blueprint, and whole blueprints in the `agents` domain that describe one
specialist bot (its task, model choice, how it's served, how a larger agent calls
it, usually `wrapper.fit: mcp` or `cli`).

### 4. Build (`scripts/build.py`)

Extend, don't restructure. New checks (all fatal, collected and printed together
like today):

- every `capabilities` value on a project exists in the vocabulary
- every blueprint: required fields present; `domain`/`status`/`executor`/
  `wrapper.fit` values valid; each `roles[].role` and `steps[].roles` value
  exists; each candidate repo is in the catalog (case-insensitive);
  every step role is declared in the blueprint's `roles`; `related` ids exist
- unique capability ids

Project status in blueprints (my call, since most seed projects are still
`status: candidate`): blueprints may cite `candidate`, `idea`, `evaluating` and
`using` projects; citing a `dropped` project is fatal. The rendered roles table
marks unreviewed (`candidate`) projects so readers can tell vetted picks from
unvetted ones. Writing a blueprint never promotes a project's status; only the
user does that.

Non-fatal warning: a candidate project lacks the role it's a candidate for in its
own `capabilities` (prints, doesn't fail; nudges keeping data in sync).

New outputs:

- `dist/blueprints/<id>.md`: rendered blueprint: summary, when to use,
  parameters, a roles table (role, why, candidates linked to GitHub, required),
  numbered steps with executor and in → out, variants, wrapper note, risks,
  related, and a Mermaid flowchart of steps generated from `in`/`out`
  (Mermaid is already in the catalog and renders on GitHub).
- `dist/BLUEPRINTS.md`: index grouped by domain (title, status, summary), then
  a **coverage** section: each role with the catalog projects that fill it, and
  a **gaps** list (roles with no tagged project, or required blueprint roles
  with no candidates).
- `dist/catalog.json` gains top-level `capabilities` and `blueprints`.
- `dist/CATALOG.md` gains a "Blueprints" column per project linking the
  blueprints that use it (empty for most at first).

### 5. Authoring skill: `.claude/skills/draft-blueprint/SKILL.md`

Same style as `discover-projects`. Triggers: "new blueprint", "how could we
build/automate X with what we have", "draft a workflow for X", /draft-blueprint.
Steps:

1. Clarify the job, domain, and who'd use it (one or two questions max).
2. Read `dist/catalog.json` and `data/capabilities.yaml`; find candidate
   projects by role, not by category.
3. Reuse existing roles; add a new one only if nothing fits (state why).
4. Write `data/blueprints/<id>.yaml` as `status: draft`; tag any newly used
   projects with their roles.
5. If a needed tool isn't in the catalog: leave `candidates` empty or partial
   and tell the user; suggest `discover-projects` or a manual add. Never cite
   a repo outside the catalog.
6. Fill `wrapper` honestly (`none` is a fine answer).
7. Run `uv run scripts/build.py`; it must pass.
8. Report: the blueprint in one paragraph, roles + chosen candidates, gaps,
   wrapper verdict.

Quality bar in the skill: parameterized not business-specific; every step has
in/out; at least one candidate per required role or an explicit gap; trade-offs
in `notes` or `variants`.

### 6. Seed blueprints (one per domain)

Chosen to exercise reuse across domains (e.g. n8n, LiteLLM, Ollama, crawlers
appear in several) and to surface at least one known gap:

| id | domain | Core of it | Example catalog projects |
| --- | --- | --- | --- |
| `lead-generation-pipeline` | business | Find, enrich, score, and load prospects into a CRM, draft outreach | Crawl4AI/Firecrawl, Twenty, n8n, LiteLLM, Marketing Skills |
| `content-research-to-publish` | content | Research a topic, outline, draft, edit, repurpose to short video, publish | Last30days, Agent-Reach, Humanizer, Harper, Ghost, MoneyPrinterTurbo/Remotion, n8n |
| `self-hosted-saas-foundation` | software | Backend, auth, search, deploy, git, monitoring for a multi-tenant SaaS | Supabase/Appwrite, Coolify, Gitea, Meilisearch, Uptime Kuma, Grafana; **identity is a gap** (e.g. Zitadel not yet in catalog) |
| `private-document-ai-service` | products | Sellable service: ingest a client's documents, private RAG chat on local models | MinerU/Docling/MarkItDown, RAGFlow/LlamaIndex, Ollama, Open WebUI |
| `opportunity-scan-and-validation` | research | Watch trends and competitors, gather demand signals, produce a go/no-go brief | TrendRadar, ChangeDetection, Open SEO, DeerFlow, World Monitor |
| `repo-scout-minibot` | agents | Small fine-tuned model that triages GitHub repos (does it work? what role?) for this catalog, served locally, called by Claude via MCP | MiniMind/nanochat, Unsloth, Ollama/llama.cpp, MCP Reference Servers |

The last one deliberately dogfoods the repo: it's the mini-bot version of the
`discover-projects` judgment step.

### 7. Docs

- `data/_schema.yaml`: document `capabilities` on projects; add a commented
  reference blueprint shape (or a sibling `data/_blueprint_schema.yaml`).
- `README.md`: short "Blueprints" section: what they are, where they live,
  how to add one (skill), link to `dist/BLUEPRINTS.md`.

## Left to the builder

- Exact role ids and descriptions (keep coarse; see anti-goals).
- Exact Markdown layout of rendered blueprints and the Mermaid generation rule
  (an edge from step A to B when an `out` of A appears in B's `in`).
- Whether the blueprint reference shape lives in `_schema.yaml` or its own file.
- Seed blueprint content details, within the table above; candidates must be
  real catalog repos at build time.
