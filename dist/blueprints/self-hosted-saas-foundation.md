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
- **Out:** live multi-tenant app, audit trail, isolation report, restore report, alerts and dashboards

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `deploy-platform` | Builds and runs every service and database from git pushes. | [Coolify](https://github.com/coollabsio/coolify) | yes |
| `git-hosting` | Private repos and CI that trigger deploys. | [Gitea](https://github.com/go-gitea/gitea) | no |
| `backend-platform` | Database, login, APIs, storage and functions without writing the plumbing. Supabase separates tenants with Postgres row-level security; Appwrite does it with teams and permissions. | [Supabase](https://github.com/supabase/supabase), [Appwrite](https://github.com/appwrite/appwrite) | yes |
| `identity` | Single sign-on for business customers, and one login across several products. For one product, the backend platform's own login is enough. | [Zitadel](https://github.com/zitadel/zitadel), [Keycloak](https://github.com/keycloak/keycloak) | no |
| `authorization` | Only when permissions go beyond "member of this tenant with this role". OpenFGA fits sharing, such as folders, teams and owners. Cerbos fits written rules shared by several apps. Casbin is a library inside one app. This adds to the database's tenant rules and never replaces them. | [OpenFGA](https://github.com/openfga/openfga) (unreviewed), [Cerbos](https://github.com/cerbos/cerbos) (unreviewed), [Casbin](https://github.com/apache/casbin) (unreviewed) | no |
| `secrets-management` | Only when several people or services need the same keys. SOPS keeps them encrypted in Git with no server to run. OpenBao and Infisical are servers, for access per person and a record of who read what. | [SOPS](https://github.com/getsops/sops) (unreviewed), [OpenBao](https://github.com/openbao/openbao) (unreviewed), [Infisical](https://github.com/Infisical/infisical) (unreviewed) | no |
| `audit-log` | Only when customers or auditors ask who did what, and when. pgAudit records database activity; the app has to record its own actions. | [pgAudit](https://github.com/pgaudit/pgaudit) (unreviewed) | no |
| `search-engine` | Fast in-app search over tenant content. | [Meilisearch](https://github.com/meilisearch/meilisearch) | no |
| `app-email` | Sends invites, resets and notifications. Posthorn passes them to an outside provider you choose, the easiest way to stay out of spam. Plunk adds a dashboard and templates but needs Amazon SES. Postal sends from your own server. | [Posthorn](https://github.com/craigmccaskill/posthorn) (unreviewed), [Plunk](https://github.com/useplunk/plunk) (unreviewed), [Postal](https://github.com/postalserver/postal) (unreviewed) | no |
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
    s3["Set up shared secrets"]
    s4["Deploy backend"]
    s5["Add tenant-aware login"]
    s6["Add detailed permissions"]
    s7["Build product features"]
    s8["Add search"]
    s9["Wire email and jobs"]
    s10["Record who did what"]
    s11["Test tenant separation"]
    s12["Back up and test a restore"]
    s13["Monitor"]
    s14["Launch"]
    s1 --> s2
    s1 --> s3
    s1 --> s4
    s2 --> s3
    s2 --> s7
    s3 --> s4
    s4 --> s5
    s5 --> s6
    s5 --> s7
    s6 --> s7
    s7 --> s8
    s7 --> s9
    s7 --> s10
    s7 --> s11
    s7 --> s12
    s7 --> s13
    s7 --> s14
    s8 --> s11
    s9 --> s11
    s10 --> s11
    s11 --> s14
    s12 --> s14
    s13 --> s14
```

## Steps

1. **Provision platform** · human · `deploy-platform`
   Install the deploy platform and create its admin account right away. Turn on two-factor login, and keep admin pages and databases off the public internet. Run test and production separately.
   _servers, domain → platform host_

2. **Set up git and CI** · tool · `git-hosting`
   Host repos and connect push-to-deploy, to test first. Run CI jobs on a separate server, and only for repos you trust, because they run code.
   _platform host → repos with CI_

3. **Set up shared secrets** · human · `secrets-management`
   Optional. Create new secrets for each environment and decide who can read which. With SOPS, commit only encrypted files, block plain ones with a check before each commit, and copy the values into the deploy platform. Keep a copy of the main key away from the servers and the repo. When someone leaves, change the secrets they could read; removing their key isn't enough. Without this role, keep secrets in the deploy platform.
   _platform host, repos with CI → managed secrets_

4. **Deploy backend** · tool · `backend-platform`
   Deploy the backend with new secrets instead of the example ones. Create tenant and membership tables, put a tenant id on every tenant table, and turn on row-level security for each one (or teams and permissions in Appwrite). Give each tenant its own private channel for live updates. Keep the secret key on the server, because it skips those rules.
   _platform host, managed secrets → database and APIs_

5. **Add tenant-aware login** · tool · `backend-platform`, `identity`
   Decide who belongs to which tenant from the membership table, or from a token field only the server can set, never one users can edit. With an outside identity provider, map its organization id to that membership; this doesn't happen by itself.
   _database and APIs → tenant-aware login_

6. **Add detailed permissions** · agent · `authorization`
   Optional. Write down who may do what, get a human to approve it, then turn it into rules. Check them on the server for every request, and refuse when the permission service doesn't answer. Include the tenant in every check, and test what must be refused as well as what is allowed. Without this role, a role column in the membership table is enough.
   _tenant-aware login → permission rules_

7. **Build product features** · agent
   Coding agents build the product on the skeleton; specs and review stay with a human. For every change the agent answers, with the file or test that shows it: does each new table keep customers' data apart? Is there a test where customer A tries to read and change customer B's data? Can the database change be undone? Which packages were added, and why?
   _tenant-aware login, permission rules, repos with CI → test app_

8. **Add search** · tool · `search-engine`
   Index tenant content with its tenant id. Give each user a short-lived tenant token made on the server, so the filter can't be removed in the browser.
   _test app → search index_

9. **Wire email and jobs** · tool · `app-email`, `job-queue`
   Send invites, password resets and notifications as queued jobs with retries. Each job carries its tenant id and checks it. Set up SPF, DKIM and DMARC. Point the backend's own login emails at the same sender. On the test server, catch all mail with a tool such as Mailpit so nothing reaches real people. Before launch, test real delivery to the big mail providers.
   _test app → transactional email_

10. **Record who did what** · agent · `audit-log`
   Optional. For actions such as invites, role changes, exports and deletes, the app writes the person, tenant, action, item and time to a table it can add to but not change. Use pgAudit for database activity, limited to sensitive tables. Send both to a separate server, leave out passwords and personal data, and decide how long to keep them.
   _test app → audit trail_

11. **Test tenant separation** · human
   Create two tenants and try to read, change and delete the other's data through the API, files, search, live updates, background jobs and audit records. Try with no login and after removing a member too. Do the same on your own data to prove each request works, and switch a rule off to prove the test notices. Make these automatic tests that block a release.
   _test app, search index, transactional email, audit trail → isolation report_

12. **Back up and test a restore** · human · `backup`, `deploy-platform`
   Back up databases, uploaded files, settings and keys to another location, each with its own tool. Then rebuild everything on an empty server from the backup alone, and time it. Repeat every few months.
   _test app → restore report_

13. **Monitor** · tool · `uptime-monitoring`, `observability`
   Check each service from outside, plus failed backups, disk space, expiring certificates and stuck jobs. Send a test alert to be sure it arrives.
   _test app → alerts and dashboards_

14. **Launch** · human · `deploy-platform`
   Go live only if separation and restore both passed and alerts arrive. Agree who patches the servers and how fast.
   _isolation report, restore report, alerts and dashboards, test app → live multi-tenant app_

## Variants

- **Simple start:** One product on Coolify and Supabase, with its built-in login, pg-boss for jobs, restic and Uptime Kuma. Skip separate identity, search and your own git server until you need them. Also skip the permission service, shared secrets and audit log until, in that order, customers need sharing or custom roles, a second person needs the keys, or a customer asks for activity records. Best first try.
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
- Mail from a new server often lands in spam, and many hosting companies block sending. This applies to Postal; Posthorn and Plunk avoid it by using an outside service, which then sees your messages and has its own price and limits
- One server for everything means one failure stops everything, including the monitoring
- A SOPS file names the key server to contact, so opening a malicious one can send your Vault or OpenBao token to an attacker. Use 3.13.2 or later, set SOPS_HC_VAULT_ALLOWLIST to your own server, and don't open files from strangers
- If the main secrets key is lost, the secrets can't be recovered; if it leaks, everything encrypted with it can be read, including old versions in Git
- A separate permission service can go down or fall out of step with the app's data. Use OpenFGA 1.23.0 or later, which fixes several wrong answers
- pgAudit can produce very large logs, and whoever controls the database server can change them; send them elsewhere
- n8n's license covers internal business use only; Huginn (MIT) can cover schedules and alerts in what customers pay for. Run the app's own background jobs on the job queue, not on either of these

## Related

- [private-document-ai-service](./private-document-ai-service.md)
- [private-office](./private-office.md)
- [app-security-check](./app-security-check.md)

## Notes

Self-hosted Supabase is one project per install, so each product needs its own (at least 4 GB of memory, 8 GB advised). Supabase has a built-in Keycloak sign-in. For Zitadel it means a custom OpenID Connect provider, and the self-hosted guide doesn't describe that setup, so try it first. After an outside sign-in, Supabase issues its own session token, so the organization id has to be added with a token hook or looked up in the membership table. Coolify backs up databases it knows, on a schedule and to other storage; check that it covers the one inside your backend. Mailflare was removed from this blueprint because it's a Google Workspace alternative, for people's mailboxes rather than an app's messages. Authorization, secrets management and audit log were added on 2026-12-29 and are untested. HashiCorp Vault and immudb were left out because their license limits selling them inside a competing product. The catalog has no general tool for recording actions inside an app: Audit.NET and PaperTrail do it, but only for .NET and Rails. App email tools were added on 2026-12-29 and are untested. They replace Stalwart here, which is mainly for people's mailboxes. Billing isn't covered here; quote-to-cash and the payment projects in the catalog can add it. Facts checked 2026-12-27. Supabase and restic were tried that day on one computer with two made-up tenants: attacks through the API, login, files and live updates all failed, and everything was restored from the backup alone. The setup is in stacks/self-hosted-saas-foundation. Coolify, Gitea, Appwrite, outside login, search, email, jobs, monitoring and a second server weren't tried. The questions in the feature step were added on 2026-12-28 and are untested.

