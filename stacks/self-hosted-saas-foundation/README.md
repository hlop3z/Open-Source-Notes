# Self-hosted SaaS foundation stack

The core of an app with many customers, where nobody can see another customer's data. It covers the backend, tenant
separation and backup steps of the
[self-hosted-saas-foundation blueprint](../../dist/blueprints/self-hosted-saas-foundation.md):
[Supabase](https://github.com/supabase/supabase)'s database, login, API, files and live updates, a small sample app, and
[restic](https://github.com/restic/restic) backups. It's a trimmed copy of Supabase's own self-hosting setup, v0.8.7,
with a newer database image.

Tried on 2026-12-28 with two made-up customers: every break-in attempt failed, and everything came back from the backup
alone.

## Start

You need Docker and [uv](https://docs.astral.sh/uv/). It used about 500 MB of memory when idle. From this folder:

```sh
uv run setup.py                       # creates .env with new secrets
docker compose up -d --wait
docker compose run --rm schema        # the sample app, once
docker compose restart realtime       # so live updates pick up the private-only setting
```

The API is at http://localhost:8250. There is no web page: your app talks to it with a Supabase client library, using
that address and `PUBLIC_KEY` from `.env`. **Never put `SECRET_KEY` in a browser or app,** because it skips every rule.

## How customers are kept apart

Everything is in [`sql/app.sql`](sql/app.sql). Copy the pattern for each new table:

1. **A `tenant_id` on every table,** and row-level security turned on.
2. **One source of truth:** the `memberships` table says who belongs where. Nothing in a user's own profile counts.
3. **Permission only for the columns people may set,** so nobody can move a row to another tenant.
4. **Links between tables include the tenant,** so a task can't point at another customer's project.
5. **Files** go in a folder named after the tenant id. **Live updates** use one private channel per tenant.

After every change, look for holes. This finds common mistakes, such as a table with its rules turned off:

```sh
docker compose run --rm check
```

## Back up and restore

Set `BACKUP_DIR` in `.env` to another disk or a network drive, keep a copy of `RESTIC_PASSWORD` away from this computer,
and run this every day with a task scheduler:

```sh
docker compose run --rm backup
```

On a new computer, copy this folder and your backup folder, then use a Bash terminal here:

```sh
# 1. Get your settings back. Type the backup password when it waits.
read -rs RESTIC_PASSWORD && export RESTIC_PASSWORD
docker run --rm -e RESTIC_PASSWORD -v "$PWD/backup:/backup:ro" restic/restic:0.20.0 -r /backup --no-lock dump latest /source/settings/env > .env

# 2. Check BACKUP_DIR in .env, then restore and start.
docker compose run --rm restore
docker compose up -d --wait
```

In Git Bash on Windows, run `export MSYS_NO_PATHCONV=1` first. A restore only runs in an empty install, and needs the same
database version that made the backup. Practise it on another computer every few months.

## Try it

On a new install: `uv run try.py`. It takes about two minutes and **deletes this stack's data**, so it refuses to run once
the sample app exists. It attacks one customer as another, before and after a full restore:

| Area | What it tries |
| --- | --- |
| API | read, count, change, delete, add, move and link rows; join another tenant |
| Login | forged and expired tokens, edited profile, not signed in, admin pages |
| Files | download, list, share, replace, copy, move, delete, tricks with `../` |
| Live updates | another tenant's channel, public channels, not signed in |
| Members | a new member, making yourself admin, access after being removed |

It also repeats the file actions on the attacker's own data, to show they work there, and switches one rule off to prove
that the test notices. Turn it into a test for your own tables, and run it before every release.

## Read this before real use

- **A removed member who is still connected keeps getting live updates** until their login token ends. They lose rows and
  files at once. Tokens last 10 minutes here (`LOGIN_SECONDS`), instead of Supabase's usual hour.
- **Turn on email checks.** `SKIP_EMAIL_CHECK=true` lets anyone register with someone else's address. Set it to `false` and
  add your mail server to the `auth` service, using the `GOTRUE_SMTP_...` settings from Supabase's guide.
- **Don't use "Postgres Changes" for live updates.** Supabase can't apply these rules to deleted rows there.
- **Use HTTPS** when anyone else connects, with a real domain in front of port 8250 and in `PUBLIC_URL`.
- **Your server code can still leak.** Anything using `SECRET_KEY`, such as background jobs, must check the tenant itself.
- **Known security issues:** the database image was updated from 17.6.1.136 to 17.12.0.013 on 2026-12-28, which fixed a
  critical problem in a compression library (CVE-2026-111497). Supabase's own setup, v0.8.7, still uses the older image.
  The scanner can't read PostgREST; it found no critical problems with a fix in the other images.
- **Updating an older install:** back up first, get the new files, then run `docker compose up -d --wait`. Tried once with
  sample data: rows, files and logins were kept, and the break-in attempts still failed. Back up again afterwards.
- **Not included:** Supabase's web dashboard, functions, image resizing and connection pooling; Coolify, single sign-on,
  search, sending email, background jobs and monitoring. Only one computer was used.
