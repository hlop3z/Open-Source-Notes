# App security check stack

Scans code for vulnerable packages, setup mistakes and leaked secrets: the scan step of the
[app-security-check blueprint](../../dist/blueprints/app-security-check.md).
Run on 2026-12-27 against a small app with planted problems, on Docker Desktop for Windows.

It reads your code and attacks nothing. Only scan code you own or may test.

## Scan a project

Make a fresh, full clone first. That leaves out local files such as `.env`, and keeps the whole history. Then run from
this folder, with your own path:

```sh
export TARGET=C:/code/my-app
docker compose run --rm secrets     # passwords and keys, in every commit
docker compose run --rm packages    # known weaknesses in packages
docker compose run --rm setup       # Dockerfile, Terraform and Kubernetes mistakes
```

Each scan ends with exit code 0 if it found nothing and 1 if it found something. You can also set `TARGET` in `.env`.

## Read the result with care

- **"Not scanned" also passes.** In the `packages` and `setup` tables, `-` means nothing was checked and `0` means
  clean. Always look which one you got.
- **Use exact versions.** `PyYAML==5.3` is checked, but `PyYAML<=5.3` is skipped. Scan lock files.
- **Replace a leaked key right away.** Deleting it from the code isn't enough; the `secrets` scan finds it in the
  history, and so can anyone else.
- **Scans can't judge your app's logic.** The sample app lets anyone read anyone's invoice, and no scan notices. That
  is what the review and manual steps of the blueprint are for.
- **A lower count isn't always safer.** An old Gotenberg image showed fewer problems than the new one, because the
  scanner couldn't see its three-year-old browser. Check the age of what you run too.
- **Only high and critical problems are shown.** Change `--severity` in `docker-compose.yml` to see the rest.
- **Compose files and running containers aren't checked** by these scans.

## Try it

```sh
uv run try.py
```

It makes a throwaway app with a vulnerable package, a container that runs as root and a key deleted from the code but
still in the history, then checks that all three are found. It takes about half a minute.

## Good to know

- **Images are pinned by digest.** Some Trivy releases carried malware for a few hours in March 2026. Before updating,
  read the release notes and security advisories, and check that the digest matches on Docker Hub and GitHub.
- **The Gitleaks image has known problems too.** On 2026-12-27 its newest version (8.30.1) had 3 critical ones, in OpenSSH
  and OpenSSL. It runs here with no network access and reads your code read-only, which lowers the risk.
- **What leaves your computer:** Trivy downloads its lists of known problems; its usage reports are turned off. The
  `secrets` scan has no network access.
- **Reports hide the secrets they find,** but still show where they are. Keep them private.
