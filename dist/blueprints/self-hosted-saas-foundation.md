# Self-hosted SaaS foundation

**Domain:** software · **Uses:** commercial, internal · **Status:** draft

The reusable base for a multi-tenant SaaS on your own servers: deploy platform, git and CI, backend, tenant-aware auth, search, transactional email and monitoring, so each new product starts from features instead of plumbing.

## When to use

You'll build more than one product, or one product with tenants (organizations, workspaces), and want control over cost and data location. Not worth it for a weekend prototype; a hosted free tier is faster there.

## Parameters

- `tenancy`: Single-tenant, shared database with tenant ids, or database per tenant.
- `hosting`: Number and size of servers, region, backups.
- `domain`: Root domain and subdomain scheme per tenant.

## Inputs and outputs

- **In:** servers, domain
- **Out:** deployed multi-tenant app skeleton, monitoring and alerts

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `deploy-platform` | Build and run every service and database from git pushes. | [Coolify](https://github.com/coollabsio/coolify) | yes |
| `git-hosting` | Private repos and CI that trigger deploys. | [Gitea](https://github.com/go-gitea/gitea) | no |
| `backend-platform` | Postgres, APIs, storage and functions without writing the plumbing. | [Supabase](https://github.com/supabase/supabase), [Appwrite](https://github.com/appwrite/appwrite) | yes |
| `identity` | Organizations, roles, SSO and per-tenant login, beyond basic app auth. | [Zitadel](https://github.com/zitadel/zitadel), [Keycloak](https://github.com/keycloak/keycloak) | yes |
| `search-engine` | Fast in-app search over tenant content. | [Meilisearch](https://github.com/meilisearch/meilisearch) | no |
| `email-server` | Transactional email (invites, resets, notifications). | [Stalwart](https://github.com/stalwartlabs/stalwart), [Mailflare](https://github.com/coworkinc/mailflare) | no |
| `job-queue` | The app's own background jobs (invites, resets, notifications) with retries. | [pg-boss](https://github.com/timgit/pg-boss) (unreviewed), [Hatchet](https://github.com/hatchet-dev/hatchet) (unreviewed), [BullMQ](https://github.com/taskforcesh/bullmq) (unreviewed) | no |
| `workflow-engine` | Optional integrations with outside services, not the app's own jobs. | [n8n](https://github.com/n8n-io/n8n), [Huginn](https://github.com/huginn/huginn) | no |
| `uptime-monitoring` | Know when something is down before customers do. | [Uptime Kuma](https://github.com/louislam/uptime-kuma) | yes |
| `observability` | Metrics and dashboards for capacity and debugging. | [Grafana](https://github.com/grafana/grafana), [Netdata](https://github.com/netdata/netdata) | no |

### License limits

- [n8n](https://github.com/n8n-io/n8n) — commercial: internal business use only

## Flow

```mermaid
flowchart TD
    s1["Provision platform"]
    s2["Set up git and CI"]
    s3["Deploy backend"]
    s4["Add tenant-aware auth"]
    s5["Build product features"]
    s6["Add search"]
    s7["Wire email and jobs"]
    s8["Monitor"]
    s1 --> s2
    s1 --> s3
    s2 --> s5
    s3 --> s4
    s4 --> s5
    s5 --> s6
    s5 --> s7
    s5 --> s8
```

## Steps

1. **Provision platform** · human · `deploy-platform`
   Install the deploy platform on the servers, point the domain, set up backups.
   _servers, domain → platform host_

2. **Set up git and CI** · tool · `git-hosting`
   Host repos and connect push-to-deploy for each service.
   _platform host → repos with CI_

3. **Deploy backend** · tool · `backend-platform`
   Deploy the backend platform; define the tenant table and row-level security.
   _platform host → database and APIs_

4. **Add tenant-aware auth** · tool · `identity`
   Connect an identity provider for organizations, roles and SSO; map its organization id to the tenant id in the database.
   _database and APIs → tenant-aware auth_

5. **Build product features** · agent
   Coding agents build the product on the skeleton; specs and review stay with a human.
   _tenant-aware auth, repos with CI → deployed app_

6. **Add search** · tool · `search-engine`
   Index tenant content with the tenant id as a filter.
   _deployed app → search index_

7. **Wire email and jobs** · tool · `email-server`, `job-queue`
   Send invites, password resets and notifications as queued jobs with retries.
   _deployed app → transactional email_

8. **Monitor** · tool · `uptime-monitoring`, `observability`
   Health checks per service, dashboards, alert routing.
   _deployed app → alerts and dashboards_

## Variants

- **Single-tenant / simple auth:** Use the backend platform's built-in auth and skip the identity step; add it later when tenants appear.
- **Managed backend:** Use the hosted tier of the backend platform, keep everything else self-hosted.

## Wrapper

**Fit:** cli

A `saas new <name>` CLI that creates the repo, the deploy app, the backend project and the monitors in one go is the reuse payoff: the second product takes minutes. Build it only after doing this by hand once.

## Risks

- Operating your own servers (patching, backups) is real ongoing work
- Tenant isolation bugs are the costliest class of bug here; test them first
- n8n's license covers internal business use only; Huginn (MIT) can cover schedules and alerts in what customers pay for. Run the app's own background jobs on the job queue, not on either of these

## Related

- [private-document-ai-service](./private-document-ai-service.md)

## Notes

Identity gap filled 2026-12-18: Zitadel and Keycloak are in the catalog and listed as candidates. Supabase Auth covers simple cases (see variant).

