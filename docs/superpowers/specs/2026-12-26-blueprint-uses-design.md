# Blueprint Uses: Design

Date: 2026-12-26
Status: approved 2026-12-26

## Intent

Say what each blueprint is meant for, so the list can be browsed by intended
use. Nice to have: show when a suggested project's license gets in the way of
that use.

## The three uses

- `commercial`: something you sell or provide to clients or customers
- `internal`: something that runs inside your own business
- `personal`: something just for you, not for a business

## Goals

- Browse blueprints by use. A blueprint can have several.
- Show a project's license limit next to it, in blueprints where it matters.

## Non-goals

- Recording or interpreting every project's license.
- Blocking a build over a license, or calling any project "safe". No limit
  recorded means "none known", not "cleared".
- Changing the existing `domain` field or grouping.

## Approaches

- **A. Labels only.** Smallest; no license help.
- **B. Labels plus `limits` on restricted projects. Picked by the user.** Covers
  browsing fully and most license trouble for little upkeep. Unchecked projects
  look the same as unrestricted ones.
- **C. License on all 261 projects with derived rules.** Most complete, but
  custom licenses still need a person to read them; too much upkeep.

## Design

**Blueprints** get a required list, at least one value:

```yaml
uses: [internal, commercial]
```

**Projects** may get `limits`, keyed by use, each a short phrase:

```yaml
limits: {commercial: "internal business use only"}
```

`notes` keeps the fuller license explanation.

**Build errors:** missing, empty or unknown `uses`; unknown key or empty text
in `limits`.

**Build warning:** a role has candidates, but every one is limited for one of
the blueprint's uses. No current blueprint should trigger it.

**Rendered output**
- `BLUEPRINTS.md`: a "By use" section above the domain sections, with a linked
  list of blueprints per use, plus a line saying no mark means no known limit,
  not a cleared license.
- Blueprint page: uses in the header line; under the roles table, a "License
  limits" list of affected candidates, only for that blueprint's uses.
- `catalog.json` carries both fields with no extra work.

**Labels for the six blueprints (proposed)**

| Blueprint | Uses |
| --- | --- |
| Content research to publish | commercial, internal, personal |
| Outbound lead generation pipeline | commercial, internal |
| Opportunity scan and validation | internal, personal |
| Private document AI service | commercial, internal |
| Self-hosted SaaS foundation | commercial, internal |
| Repo scout mini-bot | internal, personal |

**Limits to record (from the licenses read on 2026-12-26)**

| Project | Limited for | Why |
| --- | --- | --- |
| n8n, NocoDB, Oh My OpenAgent | commercial | internal business use only |
| Multica | commercial | hosting or embedding needs a commercial license |
| Dify | commercial | multi-tenant service needs permission; logo must stay |
| AutoGPT | commercial | platform can't be used in a competing product |
| LobeHub | commercial | distributing a modified version needs a license |
| MinerU | commercial | online services must credit it |
| Open WebUI | commercial, internal | branding must stay above 50 users per 30 days |
| Remotion | commercial, internal | paid license above 3 employees |
| Academic Research Skills, Awesome Claude Code | commercial, internal | non-commercial license |

## Calls made by Claude

- `uses` is required, so new blueprints can't skip it.
- Limits that apply only to separately licensed enterprise parts (Strapi,
  Meilisearch and similar) stay in `notes`, not `limits`.
- Same for source-sharing duties (AGPL, GPL): a duty, not a bar to the use.
- Joplin's apps are unrestricted and only its server is non-commercial, so that
  also stays in `notes`.
- Stalwart gets a license note: AGPLv3, enterprise parts licensed separately.
- `/draft-blueprint`, both schema references and the README section are
  updated to describe the new fields.

## Done when

Tests cover the errors, the warning and the rendered output; the build passes
with no warnings; all six blueprints appear under their uses.
