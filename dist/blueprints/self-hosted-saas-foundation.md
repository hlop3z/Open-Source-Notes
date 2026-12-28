# Self-hosted SaaS foundation

**Domain:** software · **Uses:** commercial, internal · **Status:** tried

The reusable base for a multi-tenant SaaS on your own servers: deploy platform, git and CI, backend, tenant-aware login, search, email, backups and monitoring, so each new product starts from features instead of plumbing.

## When to use

You'll build more than one product, or one product with tenants (organizations, workspaces), and want control over cost and data location. Not worth it for a weekend prototype, or if nobody can patch servers every week; a hosted service is safer there.

## Parameters

- `tenancy`: Shared database with tenant ids, or a separate database per tenant for customers who need stronger separation.
- `hosting`: Number and size of servers, and region. Plan one for production, one for builds and tests, and one elsewhere for monitoring.
- `domain`: Root domain and subdomain scheme per tenant.
- `recovery_goal`: How much data you can afford to lose, and how long you can be down.

## Inputs and outputs

- **In:** servers, domain
- **Out:** live multi-tenant app, isolation report, restore report, alerts and dashboards

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `deploy-platform` | Builds and runs every service and database from git pushes. | [Coolify](https://github.com/coollabsio/coolify) | yes |
| `git-hosting` | Private repos and CI that trigger deploys. | [Gitea](https://github.com/go-gitea/gitea) | no |
| `backend-platform` | Database, login, APIs, storage and functions without writing the plumbing. Supabase separates tenants with Postgres row-level security; Appwrite does it with teams and permissions. | [Supabase](https://github.com/supabase/supabase), [Appwrite](https://github.com/appwrite/appwrite) | yes |
| `identity` | Single sign-on for business customers, and one login across several products. For one product, the backend platform's own login is enough. | [Zitadel](https://github.com/zitadel/zitadel), [Keycloak](https://github.com/keycloak/keycloak) | no |
| `search-engine` | Fast in-app search over tenant content. | [Meilisearch](https://github.com/meilisearch/meilisearch) | no |
| `email-server` | Sends invites, resets and notifications from a server you control. | [Stalwart](https://github.com/stalwartlabs/stalwart) | no |
| `job-queue` | The app's own background jobs (invites, resets, notifications) with retries. | [pg-boss](https://github.com/timgit/pg-boss), [Hatchet](https://github.com/hatchet-dev/hatchet), [BullMQ](https://github.com/taskforcesh/bullmq) | no |
| `workflow-engine` | Optional integrations with outside services, not the app's own jobs. | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn) | no |
| `backup` | Encrypted copies away from the servers, including files the deploy platform's database backups leave out. | [restic](https://github.com/restic/restic) | yes |
| `uptime-monitoring` | Know when something is down before customers do. Run it on a different server. | [Uptime Kuma](https://github.com/louislam/uptime-kuma) | yes |
| `observability` | Metrics and dashboards for capacity and debugging. | [Grafana](https://github.com/grafana/grafana), [Netdata](https://github.com/netdata/netdata) | no |

### License limits

- [n8n](https://github.com/n8n-io/n8n) — commercial: internal business use only

## Flow

```mermaid
flowchart TD
    s1["Provision platform"]
    s2["Set up git and CI"]
    s3["Deploy backend"]
    s4["Add tenant-aware login"]
    s5["Build product features"]
    s6["Add search"]
    s7["Wire email and jobs"]
    s8["Test tenant separation"]
    s9["Back up and test a restore"]
    s10["Monitor"]
    s11["Launch"]
    s1 --> s2
    s1 --> s3
    s2 --> s5
    s3 --> s4
    s4 --> s5
    s5 --> s6
    s5 --> s7
    s5 --> s8
    s5 --> s9
    s5 --> s10
    s5 --> s11
    s6 --> s8
    s7 --> s8
    s8 --> s11
    s9 --> s11
    s10 --> s11
```

## Steps

1. **Provision platform** · human · `deploy-platform`
   Install the deploy platform and create its admin account right away. Turn on two-factor login, and keep admin pages and databases off the public internet. Run test and production separately.
   _servers, domain → platform host_

2. **Set up git and CI** · tool · `git-hosting`
   Host repos and connect push-to-deploy, to test first. Run CI jobs on a separate server, and only for repos you trust, because they run code.
   _platform host → repos with CI_

3. **Deploy backend** · tool · `backend-platform`
   Deploy the backend with new secrets instead of the example ones. Create tenant and membership tables, put a tenant id on every tenant table, and turn on row-level security for each one (or teams and permissions in Appwrite). Give each tenant its own private channel for live updates. Keep the secret key on the server, because it skips those rules.
   _platform host → database and APIs_

4. **Add tenant-aware login** · tool · `backend-platform`, `identity`
   Decide who belongs to which tenant from the membership table, or from a token field only the server can set, never one users can edit. With an outside identity provider, map its organization id to that membership; this doesn't happen by itself.
   _database and APIs → tenant-aware login_

5. **Build product features** · agent
   Coding agents build the product on the skeleton; specs and review stay with a human. For every change the agent answers, with the file or test that shows it: does each new table keep customers' data apart? Is there a test where customer A tries to read and change customer B's data? Can the database change be undone? Which packages were added, and why?
   _tenant-aware login, repos with CI → test app_

6. **Add search** · tool · `search-engine`
   Index tenant content with its tenant id. Give each user a short-lived tenant token made on the server, so the filter can't be removed in the browser.
   _test app → search index_

7. **Wire email and jobs** · tool · `email-server`, `job-queue`
   Send invites, password resets and notifications as queued jobs with retries. Each job carries its tenant id and checks it. Set up SPF, DKIM and DMARC, and test delivery to the big mail providers.
   _test app → transactional email_

8. **Test tenant separation** · human
   Create two tenants and try to read, change and delete the other's data through the API, files, search, live updates and background jobs. Try with no login and after removing a member too. Do the same on your own data to prove each request works, and switch a rule off to prove the test notices. Make these automatic tests that block a release.
   _test app, search index, transactional email → isolation report_

9. **Back up and test a restore** · human · `backup`, `deploy-platform`
   Back up databases, uploaded files, settings and keys to another location, each with its own tool. Then rebuild everything on an empty server from the backup alone, and time it. Repeat every few months.
   _test app → restore report_

10. **Monitor** · tool · `uptime-monitoring`, `observability`
   Check each service from outside, plus failed backups, disk space, expiring certificates and stuck jobs. Send a test alert to be sure it arrives.
   _test app → alerts and dashboards_

11. **Launch** · human · `deploy-platform`
   Go live only if separation and restore both passed and alerts arrive. Agree who patches the servers and how fast.
   _isolation report, restore report, alerts and dashboards, test app → live multi-tenant app_

## Variants

- **Simple start:** One product on Coolify and Supabase, with its built-in login, pg-boss for jobs, restic and Uptime Kuma. Skip separate identity, search and your own git server until you need them. Best first try.
- **Managed backend:** Use the hosted tier of the backend platform, keep everything else self-hosted. Its limits, price and data location then apply.
- **Database per tenant:** Give each customer their own backend for stronger separation. Updates, backups and monitoring multiply with every customer.

## Wrapper

**Fit:** none

The deploy platform already starts services from a repo. Keep the setup files and the separation tests in a template repo and copy it for each new product.

## Risks

- Operating your own servers (patching, backups) is real ongoing work
- Tenant isolation bugs are the costliest class of bug here; test them before every release
- Whoever controls the deploy platform controls every product on it. Coolify published critical security problems in December 2026, including full takeover of the server, fixed in 4.2.0; keep it updated and private
- Zitadel and Keycloak both fixed critical login or takeover problems in late 2026; an identity server needs updates within days
- Coolify's own backup covers its settings, not the data in your apps, files or volumes. Its encryption key (APP_KEY) must be saved separately, or the backup can't be used
- Self-hosted Supabase has no managed backups or point-in-time recovery, so you must set them up
- In Supabase, a removed member who stays connected keeps getting live updates until their login token ends; use short tokens
- Self-hosted Supabase allows public live channels unless you turn them off, and forgets that setting at every restart. Its "Postgres Changes" can't apply tenant rules to deleted rows
- Mail from a new server often lands in spam, and many hosting companies block sending; an outside sending service may be needed
- One server for everything means one failure stops everything, including the monitoring
- n8n's license covers internal business use only; Huginn (MIT) can cover schedules and alerts in what customers pay for. Run the app's own background jobs on the job queue, not on either of these

## Related

- [private-document-ai-service](./private-document-ai-service.md)
- [private-office](./private-office.md)
- [app-security-check](./app-security-check.md)

## Notes

Self-hosted Supabase is one project per install, so each product needs its own (at least 4 GB of memory, 8 GB advised). Supabase has a built-in Keycloak sign-in. For Zitadel it means a custom OpenID Connect provider, and the self-hosted guide doesn't describe that setup, so try it first. After an outside sign-in, Supabase issues its own session token, so the organization id has to be added with a token hook or looked up in the membership table. Coolify backs up databases it knows, on a schedule and to other storage; check that it covers the one inside your backend. Mailflare was removed from this blueprint because it's a Google Workspace alternative, for people's mailboxes rather than an app's messages. The catalog has no tool made for sending app email. Billing isn't covered here; quote-to-cash and the payment projects in the catalog can add it. Facts checked 2026-12-27. Supabase and restic were tried that day on one computer with two made-up tenants: attacks through the API, login, files and live updates all failed, and everything was restored from the backup alone. The setup is in stacks/self-hosted-saas-foundation. Coolify, Gitea, Appwrite, outside login, search, email, jobs, monitoring and a second server weren't tried. The questions in the feature step were added on 2026-12-28 and are untested.

