# Customer support desk stack

One inbox, routing, reply targets and a help center with LibreDesk: the "No AI" start of the
[customer-support-desk blueprint](../../dist/blueprints/customer-support-desk.md).
Run on 2026-12-27 with made-up emails, on Docker Desktop for Windows.

LibreDesk opens at http://localhost:8220, on this computer only.

## Start

Run from this folder, in Git Bash on Windows. This creates `.env` with random secrets, then starts LibreDesk:

```sh
cp .env.example .env
{
  echo "DB_PASSWORD=$(openssl rand -hex 32)"
  echo "ENCRYPTION_KEY=$(openssl rand -hex 16)"
  echo "SYSTEM_PASSWORD=Aa1-$(openssl rand -hex 12)"
} >> .env
docker compose up -d
```

Sign in as `System` with the `SYSTEM_PASSWORD` from `.env`.

## Try it with made-up emails

On a new install, start it with a throwaway mail server, then run the trial. No real email is sent.

```sh
docker compose -f docker-compose.yml -f docker-compose.test.yml up -d
uv run try.py
```

Wait until LibreDesk opens before running `try.py`. It takes about two minutes, because it waits for a reply target to
be missed. To start fresh for real use, run
`docker compose -f docker-compose.yml -f docker-compose.test.yml down -v`, which deletes everything in this stack.

## Set it up for real

1. **General settings:** set the root URL to `http://localhost:8220` or your own address. It starts as port 9000,
   which would break links in emails. Set your time zone too.
2. **Support hours:** the default is Monday to Friday, 9:00 to 17:00. Reply targets only count these hours.
3. **Reply targets:** set a first reply, a next reply and a resolution time. Without a next reply time, customers who
   write back are not covered by a target.
4. **Alerts:** always add a named person, not only the assigned one. In the trial, a request nobody had claimed
   passed its target and no alert was sent, only a red mark in the inbox.
5. **Teams and rules:** put the escalation rule first and set rules to stop at the first match. Rules look for text
   anywhere, so "refund" also matches "refunded". Expect to adjust the words.
6. **Inbox:** connect your support mailbox. Use a test address first, as LibreDesk sends replies from it.
7. **Help center:** publish your 20 most common answers. Drafts stay hidden.

## Known security issues

The images were scanned with Trivy on 2026-12-27. LibreDesk 2.10.0, the newest version that day, had no critical and 12
high findings, all in parts it is built with. Its Postgres image had one critical finding, in a small start-up helper that
doesn't use the affected feature. Update before you put this on the internet, and scan again.

## Good to know

- **Late alerts:** missed targets are checked every 5 minutes, so that alert can come a few minutes late. The trial
  checks every 10 seconds.
- **Alert emails** need a mail server in the notification settings. Until then, alerts only show inside LibreDesk.
- **Customers can't reach the help center yet.** Put LibreDesk behind HTTPS on your own domain first.
- **Back up the Docker volumes and `.env`.** `docker compose down` keeps the data; `down -v` deletes it all.
- **Customer messages are personal data.** Decide how long to keep them.
