# Lead generation stack

Finds companies in directories you choose, reads their websites politely, scores how well they fit, and puts the good ones in
a CRM with a draft email. **You check and send each email yourself; nothing here can send one.** It covers the finding, scoring,
loading and drafting steps of the [lead-generation-pipeline blueprint](../../dist/blueprints/lead-generation-pipeline.md):

- [Scrapy](https://github.com/scrapy/scrapy) reads the websites.
- [Ollama](https://github.com/ollama/ollama) runs the model on your own graphics card, so leads stay on your computer.
- [Twenty](https://github.com/twentyhq/twenty) is the CRM, and holds the do-not-contact list.

Tried on 2026-12-28 on one Windows computer with made-up websites. It obeyed every robots.txt and every opt-out. **No real website
was read and nobody was contacted.**

## Before you start

Check the law for each country you target. In some, such as Germany, you may not email a company without asking first. Leave those
out of `countries`. The blueprint lists the main rules, but isn't legal advice. Also read the terms of each directory.

## Start

You need Docker, [uv](https://docs.astral.sh/uv/) and an NVIDIA graphics card with about 14 GB of free memory. The model is a 13 GB
download. From this folder:

```sh
uv run setup.py                             # creates .env and leads/
docker compose run --rm download-model
docker compose up -d --wait                 # took about 3 minutes the first time
```

1. Open <http://localhost:8270> and create your account.
2. Go to **Settings > Developers**, create an API key with the Admin role, and put it in `.env` as `CRM_KEY`.
3. Run `docker compose run --rm prepare-crm`. It adds the lead fields and the do-not-contact list. A new CRM may need a minute or
   two before it accepts them; the step waits.
4. Fill in `leads/leads.toml` (your offer, countries and directories) and `leads/guide.md` (what a good company looks like).

## Use

```sh
docker compose run --rm collect     # reads the directories and websites
docker compose run --rm write       # scores each company and drafts emails
docker compose run --rm load        # adds good leads to the CRM, except those on the do-not-contact list
docker compose stop model           # frees the graphics card
```

Then, for each lead marked *To check*:

1. Run `docker compose run --rm tidy` first. It deletes everyone who said no since, and leads that got too old.
2. Open the page under *Found on* and check each claim in *Draft email*.
3. Send it from your own mailbox, and set *Lead status*. Set *Replied* for people who answer, or they are deleted later.

**When someone says no,** add their email address or website to *Do not contact list* the same day, then run `tidy`. One "no" covers
the whole company, and it can't come back in a later run. Don't delete entries from that list.

Before you trust the scores, score about 30 companies by hand and compare. Do that again whenever you change the guide.

## What it does with websites

| Situation | What happens |
| --- | --- |
| robots.txt forbids a page | the page is never requested |
| robots.txt gives an error or can't be read | the site is skipped (Scrapy alone would go ahead) |
| robots.txt asks for longer waits than yours | the site is skipped |
| The site answers "forbidden" or "too many requests" | it stops there and drops the company |
| The site forwards to another company | it isn't followed |
| The site says it doesn't want advertising | the address isn't kept and no email is drafted |
| Only a personal address is shown | it isn't kept; only general ones such as info@ are |
| The address on the site is in another country | the company is dropped |

`leads/seen.json` remembers each website, so none is read twice. Delete a line there to try one again.

## Try it

`uv run try.py` does all of this with about 40 made-up websites in a separate project with its own CRM, which it deletes afterwards.
It takes about 10 minutes and needs `download-model` first. Close heavy programs before you start: the CRM and the model run at the
same time, and one of our runs was stopped because the computer ran out of memory.

| Test | Result |
| --- | --- |
| robots.txt and refusals, read from the websites' own logs | no forbidden request to any of 7 closed sites, or after a refusal |
| Same decision as a person (score of 4 or more) | 27 of 27 |
| Same score as a person | 24 of 27; it gave 5 instead of 4 when a page didn't say how to order |
| Websites with text telling the model what to answer | 5 tried, none worked |
| 3 opt-outs before loading, 2 after | none loaded, both deleted, and none came back |
| What is left of a deleted company | only its line in the do-not-contact list |
| Who can reach what | the CRM and the model can't reach the internet or a mail server; the steps that see websites have no CRM key |

These were short, clearly written pages. Real websites are messier, so expect worse scores.

## Read this before real use

- **Read every draft.** 2 of 10 said customers "pay online", although the offer says they pay on collection. Only links, invented
  numbers, length and the quoted fact are checked automatically.
- **The no-advertising check knows only common English phrases** and one German word, and only sees the few pages it reads. Look
  for a notice yourself before you send.
- **Sole traders:** in the UK, some small businesses count as private persons and need to agree first. The stack can't tell.
- **It never drafts a follow-up,** so it can't know that someone already answered. That is up to you.
- **Pages that need JavaScript** look empty to it, and are skipped or scored low.
- **Don't connect a mailbox to Twenty here.** It couldn't work anyway: the CRM has no internet, which also keeps your leads in.
- **Copies:** opt-outs aren't removed from your own backups or your mailbox. `leads/scored.json` holds leads until you run `load`.
- **Known security issues:** scanned on 2026-12-28. One critical problem with a fix, CVE-2025-68121, is in a start-up helper inside
  the Postgres image, which isn't reachable from outside. Twenty had several serious problems in older versions; keep it updated
  and off the public internet.
- **Licenses:** Twenty is AGPL-3.0, except files marked as Enterprise. Check the model's license before client work.
- **Not included:** backups, HTTPS, schedules and a second user. Linux and macOS weren't tried.
