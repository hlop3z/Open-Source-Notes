# Business reporting stack

Dashboards with Metabase: the small start of the [business-reporting blueprint](../../dist/blueprints/business-reporting.md).
Run on 2026-12-27 with made-up invoices, on Docker Desktop for Windows.

Metabase opens at http://localhost:8210, on this computer only. It uses about 2 GB of memory.

## Start

Run from this folder, in Git Bash on Windows. This creates `.env` with random secrets, then starts Metabase:

```sh
cp .env.example .env
for k in METABASE_DB_PASSWORD MB_ENCRYPTION_SECRET_KEY REPORTING_PASSWORD; do
  echo "$k=$(openssl rand -hex 32)" >> .env
done
docker compose up -d
```

The first start takes about a minute. Then create your account and connect a database.

## Try it with sample invoices

Start the [quote-to-cash stack](../quote-to-cash/README.md) and run its `try.py` first. Then, from this folder:

```sh
docker compose -f docker-compose.yml -f docker-compose.quote-to-cash.yml up -d
uv run try.py
```

Wait until Metabase opens before running `try.py`, and don't create an account yourself; it makes one and prints the
password. It builds a "Money owed" dashboard and checks its totals: invoiced 2400, paid 1500, due 900, overdue 900.

## Use your own data

1. **Define each number first.** `quote-to-cash.sql` is an example: one view with a formula for each number.
   Check what each column means. In Bigcapital, `BALANCE` is the subtotal before discounts, so using it as the amount
   owed would overstate it.
2. **Make a read-only user** that can read only that view. The example hides emails, users and settings.
3. **Connect Metabase** with that user, then build the dashboard.
4. **Compare every total with the source app** before anyone relies on it.

## Known security issues

The images were scanned with Trivy on 2026-12-27. Metabase 0.66.3.4 had no known high or critical problems. Its Postgres
image had two critical findings: one in a small start-up helper that doesn't use the affected feature, and one in an XML
library with no fix yet. Metabase had several critical security updates in 2026, so keep it current.

## Good to know

- **Live systems:** each dashboard view queries your real database. If that slows it down, report from a copy.
- **One organization at a time:** the example view covers one Bigcapital organization. `try.py` picks the newest.
- **Keep a copy of `.env`.** Without `MB_ENCRYPTION_SECRET_KEY`, Metabase can't read the database passwords it saved.
- **Back up the `metabase-db` volume.** It holds your dashboards. `docker compose down` keeps it; `down -v` deletes it.
- **Email isn't set up,** so scheduled reports won't be sent until you add a mail server in Metabase's settings.
- **The free edition** has limited access controls. Check that they fit before showing sensitive numbers to a wider group.
