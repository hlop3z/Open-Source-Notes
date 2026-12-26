---
name: draft-blueprint
description: Use when designing a reusable workflow, product, service, automation or mini-bot from the projects already in this catalog. Triggers include "new blueprint", "how could we build X with what we have", "how could we automate X", "draft a workflow for X", "what could we sell using these tools", /draft-blueprint.
---

# Draft Blueprint

Write a reusable blueprint in `data/blueprints/<id>.yaml`: a recipe that combines
catalog projects **by role** to get a kind of job done. Blueprints are plans,
not implementations, and templates, not plans for one business.

Shape reference: `data/_blueprint_schema.yaml`. Good examples: the six seeds in
`data/blueprints/` (`lead-generation-pipeline` is the most complete).

## Steps

1. **Clarify the job.** What gets done, for whom, and which domain:
   `business | content | software | products | research | agents`. Ask at most
   one or two questions; propose answers rather than open-ended asks.
   Set `uses` to every intended use that fits: `commercial` (sold or provided to
   clients), `internal` (runs inside your own business), `personal` (just for you).
2. **Find candidates by role, not category.** Read `data/capabilities.yaml` and
   `dist/catalog.json` (run `uv run scripts/build.py` first if stale). A project in
   `media.yaml` can fill a role in a business blueprint.
3. **Reuse roles.** Use existing role ids. Add a new one to
   `data/capabilities.yaml` only when nothing fits, keep it coarse, and tell the
   user why. Never add a near-duplicate (`crawler` when `web-crawler` exists).
4. **Write the blueprint** with `status: draft`. Tag each cited project with the
   role it's a candidate for by adding `capabilities: [...]` right after its
   `repo:` line in `data/projects/*.yaml`. Don't reformat other lines. Never
   change a project's `status`.
   For each candidate, check `limits` and `notes` for license limits on those
   uses. If a limited project is the only option for a role, add an unlimited
   alternative or say so in `risks`. If you read a license that restricts a use,
   record it under the project's `limits`. No `limits` means unknown, not cleared.
5. **Gaps are data.** If no catalog project fills a needed role, leave
   `candidates: []` (or partial) and name the missing project in `notes`. Never
   cite a repo that isn't in the catalog. Suggest `/discover-projects` or a manual
   add.
6. **Wrapper, honestly.** Set `wrapper.fit` to `none | cli | api | mcp` with a
   short sketch of what it would expose and why. `none` is a good answer when a
   workflow engine already coordinates the tools.
7. **Build.** `uv run scripts/build.py` must pass with no warnings.
8. **Report** in one short message: the blueprint in a paragraph, roles with
   chosen candidates, gaps, the wrapper verdict, and any new roles.

## Quality bar

| Must | Avoid |
| --- | --- |
| Parameters that adapt it to any business (`target_market`, `channels`) | Naming one company or product |
| Every step has `in` and `out`, and they chain (the build draws the flow from them) | Tool lists without steps or data flow |
| `executor` set honestly; human review where judgment or risk lives | Automating away the human check on outbound or published work |
| A narrow, repeated judgment marked `small-model` (mini-bot opportunity) | `small-model` on open-ended reasoning |
| At least one candidate per required role, or an explicit gap | Repos outside the catalog |
| Trade-offs in `variants` or `notes`; real `risks` | Marketing copy |
