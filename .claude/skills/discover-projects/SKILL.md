---
name: discover-projects
description: Use when looking for new open-source projects to add to this catalog, refreshing it with what's trending on GitHub, or reviewing candidates found by discovery. Triggers include "find new repos", "what's trending", "discover projects", "update the catalog", /discover-projects.
---

# Discover Projects

Find new open-source repos that would be useful for running a business, an
enterprise, or AI agents, and add them to `data/projects/*.yaml` as
`status: candidate` for the user to review.

The script does the mechanical work (collect, dedupe, metadata). You do the
judgment: does it work, does it fit, where does it go, what is it for.

## Steps

1. **Collect.** Run `uv run scripts/discover.py --limit 60`. It prints a JSON
   list of repos not already in `data/projects/` or `data/seen.yaml`, with
   stars, license, last push, topics, where each was found, and `flags`
   (stale, license, tiny). Flags are hints for step 2, not automatic skips.
2. **Judge each candidate** with the criteria below. For anything not obvious
   from the description, read the README: `gh repo view OWNER/REPO`.
3. **Add keepers** to the best-fitting `data/projects/<category>.yaml`
   (see "Entry format"). Create a new category file only when 3+ keepers share
   a theme no existing file covers.
4. **Record skips** in `data/seen.yaml` so they aren't proposed again.
5. **Build.** Run `uv run scripts/build.py`. It must pass. It reports bad
   statuses, missing fields and duplicate repos.
6. **Report** to the user: a table of what was added (name, category, one line
   on why), the count skipped, and any you were unsure about.

## Criteria: keep if it works and is useful

Content and subject matter are not a filter: NSFW, uncensored, offensive
security and the like are kept if they meet the bar below.

| Keep signal | Skip signal |
| --- | --- |
| Real, runnable code with install/usage instructions | README-only, "coming soon", empty or template repo |
| Pushed in the last ~60 days | Abandoned (no push in 6+ months) |
| Has a usable use case: a tool, app, agent, skill, model, or library someone would run | Personal dotfiles, homework, demo-only, one-off experiments |
| Stars that make sense for its age and code size | Star-farmed: huge stars, days old, little code |
| Clear license | Scam/malware: free "keys" or proxies to paid APIs, "cracked" tools, credential or wallet harvesting |

- **Curated lists** (`awesome-*`) and **skill collections** are kept only when
  they are a strong resource for the catalog's themes.
- **License missing or `NOASSERTION`**: keep it if it otherwise qualifies,
  and add `notes: No clear license` so the user can decide.
- **Generic dev infrastructure** (web frameworks, linters, databases) goes in
  only when it is a notable alternative to a commercial product or clearly
  useful for running the stack (`dev.yaml`).

## Entry format

```yaml
  - name: Hindsight
    repo: hindsightai/hindsight        # exact owner/name from the JSON
    purpose: Agent memory that learns  # short English phrase
    # replaces: [Product]              # only when it's an alternative to a named product
    tags: [agents, memory]
    status: candidate
    found: 2026-12-18                  # today
    via: GitHub Trending (weekly)      # the JSON's `via`
    notes: No clear license            # only if there is something to flag
```

Always set `purpose`, written in English even if the repo's description is
not. Add `replaces` when there is a commercial counterpart. Field reference:
`data/_schema.yaml`.

## Recording skips

Add to the `seen:` list in `data/seen.yaml` with a short reason:

```yaml
seen:
  - repo: someone/dotfiles
    reason: personal config
    date: 2026-12-18
```

## Common mistakes

- Skipping a repo because of its subject matter. Judge only whether it works and is useful.
- Writing `repo` with different capitalisation or a URL. Copy `repo` from the JSON exactly.
- Changing the status of existing entries. Only the user promotes `candidate`
  to `idea` or other statuses.
- Forgetting `seen.yaml`, so the same rejects come back next run.

## Sources

`discover.py` pulls GitHub Trending (daily and weekly), the `searches:`
queries in `data/sources.yaml`, and Trendshift weekly if `TRENDSHIFT_TOKEN` is set
(paid). To widen or narrow discovery, edit `searches:`. Don't change the script for this.
