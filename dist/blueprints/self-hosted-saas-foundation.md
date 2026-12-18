# Self-hosted SaaS foundation

**Domain:** software · **Status:** draft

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
| `deploy-platform` | Build and run every service and database from git pushes. | [Coolify](https://github.com/coollabsio/coolify) (unreviewed) | yes |
| `git-hosting` | Private repos and CI that trigger deploys. | [Gitea](https://github.com/go-gitea/gitea) (unreviewed) | no |
| `backend-platform` | Postgres, APIs, storage and functions without writing the plumbing. | [Supabase](https://github.com/supabase/supabase) (unreviewed), [Appwrite](https://github.com/appwrite/appwrite) (unreviewed) | yes |
| `identity` | Organizations, roles, SSO and per-tenant login, beyond basic app auth. | _gap: none in catalog_ | yes |
| `search-engine` | Fast in-app search over tenant content. | [Meilisearch](https://github.com/meilisearch/meilisearch) (unreviewed) | no |
| `email-server` | Transactional email (invites, resets, notifications). | [Stalwart](https://github.com/stalwartlabs/stalwart), [Mailflare](https://github.com/coworkinc/mailflare) | no |
| `workflow-engine` | Background jobs and integrations without custom workers. | [n8n](https://github.com/n8n-io/n8n) (unreviewed) | no |
| `uptime-monitoring` | Know when something is down before customers do. | [Uptime Kuma](https://github.com/louislam/uptime-kuma) (unreviewed) | yes |
| `observability` | Metrics and dashboards for capacity and debugging. | [Grafana](https://github.com/grafana/grafana) (unreviewed), [Netdata](https://github.com/netdata/netdata) (unreviewed) | no |

## Flow

```mermaid
flowchart TD
    provision["Provision platform"]
    repos["Set up git and CI"]
    backend["Deploy backend"]
    auth["Add tenant-aware auth"]
    features["Build product features"]
    search["Add search"]
    email["Wire email and jobs"]
    monitor["Monitor"]
    provision --> repos
    provision --> backend
    repos --> features
    backend --> auth
    auth --> features
    features --> search
    features --> email
    features --> monitor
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

7. **Wire email and jobs** · tool · `email-server`, `workflow-engine`
   Invites, password resets and notifications via jobs.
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

## Related

- [private-document-ai-service](./private-document-ai-service.md)

## Notes

Gap: no identity provider is in the catalog yet. Zitadel (zitadel/zitadel) is the intended candidate for multi-tenant organizations and SSO; add it to the catalog, then list it here. Supabase Auth covers simple cases (see variant).

