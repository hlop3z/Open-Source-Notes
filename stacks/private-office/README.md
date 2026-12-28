# Private office stack

Shared passwords and documents on your own computer, with encrypted backups. It's a small version of the
[private-office blueprint](../../dist/blueprints/private-office.md):
[Vaultwarden](https://github.com/dani-garcia/vaultwarden) for passwords,
[Docmost](https://github.com/docmost/docmost) for documents and [restic](https://github.com/restic/restic) for backups.

Tried on 2026-12-27 with made-up data: everything was deleted, then restored from the backup alone.

## Start

You need Docker. From this folder:

```sh
cp .env.example .env     # then fill in the three blanks
docker compose up -d
```

| Service | Open |
| --- | --- |
| Passwords (Vaultwarden) | https://localhost:8240 (your browser will warn about the certificate; see below) |
| Documents (Docmost) | http://localhost:8241 |

Create your accounts, then **close sign-ups**: set `SIGNUPS_ALLOWED=false` in `.env` and run `docker compose up -d` again.

**Keep `RESTIC_PASSWORD` somewhere outside this computer,** such as on paper. If it's lost, so is every backup. Don't keep
it only in Vaultwarden.

## Back up

Set `BACKUP_DIR` in `.env` to a folder on another disk or a network drive, then run this every day with your
computer's task scheduler:

```sh
docker compose run --rm backup
```

It exports both databases safely while the apps run, saves them with the uploaded files and settings, and checks the
result. Anything added after the last backup is lost in a disaster.

## Restore

On a new computer, copy this folder and your backup folder, then use a Bash terminal here:

```sh
# 1. Get your settings back. Type the backup password when it waits.
read -rs RESTIC_PASSWORD && export RESTIC_PASSWORD
docker run --rm -e RESTIC_PASSWORD -v "$PWD/backup:/backup:ro" restic/restic:0.20.0 -r /backup --no-lock dump latest /source/settings/env > .env

# 2. Check BACKUP_DIR in .env, then restore and start.
docker compose run --rm restore
docker compose up -d
```

Change `$PWD/backup` if your backup is elsewhere. In Git Bash on Windows, run `export MSYS_NO_PATHCONV=1` first.
A restore only runs in a new, empty install. If it says `restore-files` didn't complete, there is already data.

**Practise this on another computer every few months.** A backup you haven't restored is only a hope.

## Try it

On a new install: `uv run try.py`. It takes under a minute. **It deletes this stack's data**, so it refuses to run once
Docmost has users. It covers a password, a page and a file attached to each, on one computer only.

## Good to know

- **The certificate warning:** Vaultwarden's page needs HTTPS, so the stack makes its own certificate. That's fine on this
  computer. For other people and phones, you need a private network and a real domain name.
- **Backups are never deleted automatically.** They grow over time. See restic's `forget` command before removing any.
- **Someone who controls this computer can delete the backup folder too.** Keep a second copy they can't reach.
- **Not included:** file sync, and monitoring that warns you when a backup fails. Run monitoring on another machine.
- **Updates:** both apps fixed serious security problems in 2026. Back up, change the version in
  `docker-compose.yml` (Vaultwarden, Postgres and restic appear more than once), and start again.
