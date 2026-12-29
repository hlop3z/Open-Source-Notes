# Private office

**Domain:** business · **Uses:** commercial, internal, personal · **Status:** tried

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
| `file-sync` | Keeps files the same across devices. | [Syncthing](https://github.com/syncthing/syncthing), [rclone](https://github.com/rclone/rclone) | no |
| `backup` | Keeps dated, encrypted copies away from the server. restic is made for this. Rclone can copy and encrypt, but you must manage the dated copies yourself. | [restic](https://github.com/restic/restic), [rclone](https://github.com/rclone/rclone) | yes |
| `team-wiki` | Shared documents and notes. | [Docmost](https://github.com/docmost/docmost), [AFFiNE](https://github.com/toeverything/AFFiNE), [Memos](https://github.com/usememos/memos) | no |
| `project-management` | Shared tasks. | [Plane](https://github.com/makeplane/plane) | no |
| `media-library` | Photos and videos. | [Immich](https://github.com/immich-app/immich) | no |
| `remote-access` | Three different jobs. RustDesk helps other people with their computers, TailRemote reaches your own computers when nobody is there, and Motty manages servers. Install only what you need. | [RustDesk](https://github.com/rustdesk/rustdesk), [TailRemote](https://github.com/LewisOrton/tailremote), [Motty](https://github.com/t8y2/motty) | no |
| `uptime-monitoring` | Warns you when a service stops. | [Uptime Kuma](https://github.com/louislam/uptime-kuma) | yes |

## Flow

```mermaid
flowchart TD
    s1["Choose what to move"]
    s2["Prepare the server"]
    s3["Install the tools"]
    s4["Set up backups"]
    s5["Test the restore"]
    s6["Watch it"]
    s7["Move people"]
    s1 --> s2
    s1 --> s3
    s2 --> s3
    s3 --> s4
    s3 --> s6
    s3 --> s7
    s4 --> s5
    s4 --> s6
    s5 --> s7
    s6 --> s7
```

## Steps

1. **Choose what to move** · human
   List each subscription, its cost, its data and how to export it. Try the export now. Start with two, and name who looks after the server and who stands in for them.
   _current subscriptions → move plan_

2. **Prepare the server** · human · `deploy-platform`
   Set up updates, HTTPS, a private network and separate admin accounts. Vaultwarden's web page doesn't work without HTTPS, even on one computer.
   _server, move plan → prepared server_

3. **Install the tools** · tool · `password-manager`, `file-sync`, `team-wiki`, `project-management`, `media-library`, `remote-access`
   Install only the chosen services at fixed versions and turn off open sign-up. Use test data only. For remote access, list who may connect to which computer before you install it, and check that someone not on the list can't.
   _prepared server, move plan → installed tools_

4. **Set up backups** · tool · `backup`
   Export each database with its own tool, then copy the exports, uploaded files, settings and secret keys to encrypted storage somewhere else. Without its keys, an app may not be able to read restored data. Keep several dated copies, and don't let the server delete old ones. Store the backup password outside the password manager.
   _installed tools → off-site backup_

5. **Test the restore** · human
   On another machine, using only the off-site copy and the written instructions, restore every service. Sign in, open a password, a page and an attached file, and time it. Compare with the recovery target. Repeat every few months.
   _off-site backup → tested backup_

6. **Watch it** · tool · `uptime-monitoring`
   Alert when a service stops or a backup doesn't arrive. Run the monitor on a different machine, or it goes down with the server.
   _installed tools, off-site backup → alerts_

7. **Move people** · human
   Only after the restore works, import the real data. Run both systems for two weeks, then cancel the subscription and delete the exported files, which can hold passwords in plain text.
   _installed tools, tested backup, alerts → running office tools_

## Variants

- **Personal:** Passwords, file sync and photos only, still with tested backups.
- **Managed for clients:** One separate server per client, with updates and restore tests in the contract.

## Wrapper

**Fit:** none

Coolify already manages the services.

## Risks

- File sync is not a backup; a deletion is copied everywhere, and Rclone's sync command also deletes at the destination
- Copying a database's files while it runs can give a broken backup; use its export command
- Losing the password server's backup can lock everyone out, and so can keeping the backup password only inside it
- Vaultwarden, Plane, Immich, Docmost, Rclone and Uptime Kuma all published high or critical security problems in 2026; install updates promptly
- Coolify controls the whole server and had critical problems in 2026; keep its page on the private network
- You become responsible for updates and outages
- Remote access tools are a target for attackers; limit who can connect. RustDesk uses its makers' public server unless you run your own
- TailRemote never asks the person at the computer to approve a connection. Anyone your Tailscale network lets reach it can take control, so allow only named people and devices, and don't put it on other people's computers without their clear agreement
- TailRemote's Direct mode doesn't encrypt the login. Use its Tailscale mode, never open Direct mode to the internet, and use 2.3.0 or later
- Motty can hold the logins to all your servers, so protect the computer it runs on. Leave its MCP server off, and don't let its AI assistant run commands on servers that hold real data
- Docmost and AFFiNE have paid parts with separate licenses

## Related

- [self-hosted-saas-foundation](./self-hosted-saas-foundation.md)

## Notes

Email is left out on purpose because running a mail server is much harder. Vaultwarden is unofficial but works with Bitwarden apps. RustDesk's own server program isn't in the catalog. The Personal variant is the easiest first try. Facts checked 2026-12-27. Vaultwarden, Docmost and restic were tried that day on one computer: all data was deleted, then restored from the backup alone. The other tools and a second machine weren't tried. TailRemote and Motty were added on 2026-12-29 from their own documentation and have not been run. TailRemote's default mode needs Tailscale, an outside service that isn't in the catalog. The setup is in stacks/private-office.

