# Quote to cash stack

Signing and accounting: the first part of the [quote-to-cash blueprint](../../dist/blueprints/quote-to-cash.md).
Run on 2026-12-27 with made-up data, on Docker Desktop for Windows.

| App | For | Open |
| --- | --- | --- |
| DocuSeal | Sending and signing agreements | http://localhost:8201 |
| Bigcapital | Quotes, invoices, payments and books | http://localhost:8200 |

Port 8202 serves Bigcapital's attachments. All ports are open to this computer only.
The stack uses about 1 GB of memory when idle.

## Start

Run from this folder, in Git Bash on Windows. This creates `.env` with random secrets, then starts everything:

```sh
cp .env.example .env
for k in DB_PASSWORD DB_ROOT_PASSWORD APP_JWT_SECRET DOCUSEAL_DB_PASSWORD \
         DOCUSEAL_SECRET_KEY_BASE GARAGE_RPC_SECRET S3_SECRET_ACCESS_KEY; do
  echo "$k=$(openssl rand -hex 32)" >> .env
done
echo "S3_ACCESS_KEY_ID=GK$(openssl rand -hex 12)" >> .env
docker compose up -d
```

Create your account in each app. Then set `SIGNUP_DISABLED=true` in `.env` and run `docker compose up -d` again.

To check a test install, run `uv run try.py`. It creates a sample organization in Bigcapital, then a quote,
an invoice, its PDF and a payment, plus an overdue invoice and a draft. It takes about a minute.
To see those numbers on a dashboard, add the [business-reporting stack](../business-reporting/README.md).

## From quote to paid

1. **Quote:** create an estimate in Bigcapital and mark it approved.
2. **Agreement template, once:** upload your contract to DocuSeal and place the fields. Name each field you want
   filled in, such as `Total`; the API rejects fields without a name.
3. **Agreement:** send it from DocuSeal, or through its API with the price filled in and the agreement number as
   `external_id`.
4. **Invoice:** turn the estimate into an invoice, with the agreement number as the reference.
5. **Payment:** record it against the invoice.

The two apps are not connected to each other yet. The agreement number is what links them.

## Good to know

- **Email isn't set up.** Without it, copy signing links and send invoices yourself. Bigcapital's mail settings
  are in `.env`; DocuSeal's are on its settings page.
- **Card payments aren't set up.** Bigcapital can connect to Stripe, which needs its own keys and a public address.
- **Other people can't open signing links yet.** They point at `localhost`. To use this with clients, put both apps
  behind HTTPS on your own domain, and update DocuSeal's App URL and the `BASE_URL` and `S3_ENDPOINT` values.
- **Attachments** open in Chrome, Edge and Firefox through `garage.localhost`. Other browsers may not find that address.
- **Back up the Docker volumes and `.env`.** `docker compose down` keeps the data; `down -v` deletes it all.
- **Versions are pinned.** Read the release notes and back up before raising them.
- **Different from upstream:** a newer MariaDB, Gotenberg and Garage, Garage set up automatically, and no automatic updater.
- **Invoice PDFs use a different font** (Liberation Sans instead of Open Sans). Gotenberg would fetch that font from
  Google, and this stack gives it no internet access. Company logos work.

## Known security issues

The images were scanned with Trivy on 2026-12-27; see the [app-security-check stack](../app-security-check/README.md).

- **Bigcapital's server** (0.25.60) includes libraries with 13 known critical problems. Version 0.25.61, from
  2026-12-28, has the same ones. Most can only be fixed by Bigcapital. Whether they can be used against the app wasn't checked, so keep this stack on
  your own computer or a private network, and turn off sign-ups.
- **Gotenberg** was updated from 8.40.0 to 9.17.1 on 2026-12-28, which fixed 3 critical problems in its browser. One in an
  XML library has no fix yet. It has no internet access and runs no JavaScript here. Invoice PDFs and images from the file
  storage still worked after the update.
- **The database images** have one critical finding in a small start-up helper, which doesn't use the affected feature.
  The Postgres image also has one in an XML library, with no fix yet.
- **Garage** can't be checked by the scanner. It was updated to 2.6.0 for its security fixes. Don't go back to an older
  version after updating.

Update often, and scan again when you do.
