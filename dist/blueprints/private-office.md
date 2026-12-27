# Private office

**Domain:** business · **Uses:** commercial, internal, personal · **Status:** draft

Replace common office subscriptions with tools you host: passwords, files, documents, notes, projects, photos and remote help, with backups that have been tested.

## When to use

Small teams or homes that want control of their data and have someone to look after a server. Not for teams with nobody to handle updates and backups.

## Parameters

- `people`: How many users and what each may access.
- `services`: Which subscriptions to replace first.
- `recovery_target`: How much data you can lose and how long you can be offline.

## Inputs and outputs

- **In:** current subscriptions, server
- **Out:** running office tools, tested backup

## Roles

| Role | Why | Candidates | Required |
| --- | --- | --- | --- |
| `deploy-platform` | Installs and updates the services in one place. | [Coolify](https://github.com/coollabsio/coolify) | no |
| `password-manager` | Shared and private passwords. | [Vaultwarden](https://github.com/dani-garcia/vaultwarden) | yes |
| `file-sync` | Keeps files the same across devices and copies backups elsewhere. | [Syncthing](https://github.com/syncthing/syncthing), [rclone](https://github.com/rclone/rclone) | yes |
| `team-wiki` | Shared documents and notes. | [Docmost](https://github.com/docmost/docmost), [AFFiNE](https://github.com/toeverything/AFFiNE), [Memos](https://github.com/usememos/memos) | no |
| `project-management` | Shared tasks. | [Plane](https://github.com/makeplane/plane) | no |
| `media-library` | Photos and videos. | [Immich](https://github.com/immich-app/immich) | no |
| `remote-access` | Helps people with their computers from anywhere. | [RustDesk](https://github.com/rustdesk/rustdesk) | no |
| `uptime-monitoring` | Warns you when a service stops. | [Uptime Kuma](https://github.com/louislam/uptime-kuma) | yes |

## Flow

```mermaid
flowchart TD
    s1["Choose what to move"]
    s2["Prepare the server"]
    s3["Install the tools"]
    s4["Back up and restore"]
    s5["Move people"]
    s1 --> s2
    s1 --> s3
    s2 --> s3
    s3 --> s4
    s3 --> s5
    s4 --> s5
```

## Steps

1. **Choose what to move** · human
   List each subscription, its cost, its data and how to export it. Start with two.
   _current subscriptions → move plan_

2. **Prepare the server** · human · `deploy-platform`
   Set up updates, HTTPS, a private network and separate admin accounts.
   _server, move plan → prepared server_

3. **Install the tools** · tool · `password-manager`, `team-wiki`, `project-management`, `media-library`, `remote-access`
   Install only the chosen services at fixed versions and turn off open sign-up.
   _prepared server, move plan → installed tools_

4. **Back up and restore** · human · `file-sync`, `uptime-monitoring`
   Keep an encrypted copy elsewhere, restore it on another machine and turn on alerts.
   _installed tools → tested backup_

5. **Move people** · human
   Import the data, run both systems for two weeks, then cancel the subscription.
   _installed tools, tested backup → running office tools_

## Variants

- **Personal:** Passwords, file sync and photos only.
- **Managed for clients:** One separate server per client, with updates and restore tests in the contract.

## Wrapper

**Fit:** none

Coolify already manages the services.

## Risks

- File sync is not a backup; a deletion is copied everywhere
- Losing the password server's backup can lock everyone out
- You become responsible for updates and outages
- Remote access tools are a target for attackers; limit who can connect
- Docmost and AFFiNE have paid parts with separate licenses

## Related

- [self-hosted-saas-foundation](./self-hosted-saas-foundation.md)

## Notes

Email is left out on purpose because running a mail server is much harder. Vaultwarden is unofficial but works with Bitwarden apps. Facts checked 2026-12-27; nothing was installed or run.

