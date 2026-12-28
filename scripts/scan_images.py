# /// script
# requires-python = ">=3.11"
# ///
"""Scan the images our stacks use and report critical problems that have a fix.

Usage: uv run scripts/scan_images.py            print the report, change nothing
       uv run scripts/scan_images.py --issue    also open or update a GitHub issue

A GitHub issue is the memory: its body holds a hidden list of everything already
reported, so only new problems raise a new alert.
"""

import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABEL = "image-scan"
TITLE = "Critical problems with a fix in our stack images"
CACHE = "image-scan-cache"
MAX_ROWS = 150


def image_name(ref):
    """The image without tag or digest, so a version bump isn't a new problem."""
    ref = ref.split("@")[0]
    head, _, last = ref.rpartition("/")
    return f"{head}/{last.split(':')[0]}".lstrip("/")


def findings(ref, report):
    """Critical problems with a fix: {key: row}. One row per image, problem and package."""
    out = {}
    for result in report.get("Results") or []:
        for v in result.get("Vulnerabilities") or []:
            if v.get("Severity") == "CRITICAL" and v.get("FixedVersion"):
                key = f"{image_name(ref)}|{v['VulnerabilityID']}|{v['PkgName']}"
                out[key] = {"image": ref.split("@")[0], "id": v["VulnerabilityID"], "package": v["PkgName"],
                            "installed": v.get("InstalledVersion", "?"), "fixed": v["FixedVersion"]}
    return out


def merge(current, rows):
    """Add rows. Two versions of one image share a key, so list both in the same row."""
    for key, row in rows.items():
        if key in current:
            old = current[key]
            row = {k: old[k] if v in old[k].split(" / ") else f"{old[k]} / {v}" for k, v in row.items()}
        current[key] = row


def seen_in(body):
    """Keys already reported, from the hidden list in an issue body."""
    m = re.search(r"<!-- seen: (\[.*?\]) -->", body or "", re.S)
    try:
        return set(json.loads(m.group(1))) if m else set()
    except json.JSONDecodeError:
        return set()


def code(text):
    """Outside text as inline code: no mentions, links or broken tables."""
    return "`" + re.sub(r"[^\w.,:;/@+~()<>= -]", "", str(text))[:120] + "`"


def table(rows):
    out = ["| Image | Problem | Package | Installed | Fixed in |", "| --- | --- | --- | --- | --- |"]
    ordered = sorted(rows, key=lambda r: (r["image"], r["id"], r["package"]))
    for r in ordered[:MAX_ROWS]:
        out.append("| " + " | ".join(code(r[k]) for k in ("image", "id", "package", "installed", "fixed")) + " |")
    if len(ordered) > MAX_ROWS:
        out.append(f"\n{len(ordered) - MAX_ROWS} more are not shown.")
    return "\n".join(out)


def issue_body(current, unchecked, seen):
    parts = ["The weekly scan found critical problems that a newer version of the package fixes. "
             "Look for a newer image, update it in `stacks/`, rerun that stack's `try.py`, then update its README.",
             "The fix may still have to come from the image's own developers. "
             "Being listed doesn't prove that a problem can be used against the app.",
             table(current.values()) if current else "Nothing is open right now."]
    if unchecked:
        parts.append("Not checked, because the scanner can't read them: "
                     + ", ".join(code(i) for i in sorted(unchecked)) + ". Read their release notes instead.")
    parts.append(f"<!-- seen: {json.dumps(sorted(seen))} -->")
    return "\n\n".join(parts)


def plan(current, unchecked, issue):
    """What to do with the issue: a list of (action, text). `issue` is the latest one or None."""
    before = seen_in(issue["body"]) if issue else set()
    new = {k: v for k, v in current.items() if k not in before}
    body = issue_body(current, unchecked, before | set(current))
    is_open = bool(issue) and issue["state"] == "OPEN"
    if new and not is_open:
        return [("create", body)]
    if new:
        return [("edit", body), ("comment", "New since the last scan:\n\n" + table(new.values()))]
    if is_open and not current:
        return [("edit", body), ("close", "The latest scan found no critical problems with a fix.")]
    return [("edit", body)] if is_open else []


def run(*args, **kw):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", **kw)


def must(*args, **kw):
    r = run(*args, **kw)
    if r.returncode:
        sys.exit(f"FAILED {' '.join(args[:4])}: {r.stderr.strip()[-800:]}")
    return r.stdout


def base_images(dockerfile):
    """Images a Dockerfile starts from, without its own named stages."""
    found, stages = set(), set()
    for ref, stage in re.findall(r"^FROM\s+(?:--\S+\s+)*(\S+)(?:\s+AS\s+(\S+))?", dockerfile, re.I | re.M):
        if ref.lower() not in stages and ref != "scratch":
            found.add(ref)
        stages.add(stage.lower())
    return found


def stack_images():
    """Images of every stack, without needing its .env. For images a stack builds, what they start from."""
    images = set()
    for path in sorted((ROOT / "stacks").glob("*/docker-compose.yml")):
        config = json.loads(must("docker", "compose", "-f", str(path), "--profile", "*", "config",
                                 "--no-interpolate", "--format", "json"))
        for service in config["services"].values():
            if "build" in service:
                build = service["build"]
                images |= base_images((Path(build["context"]) / build.get("dockerfile", "Dockerfile")).read_text(encoding="utf-8"))
            else:
                images.add(service["image"])
    return sorted(images)


def scan(trivy, ref):
    """Trivy reads the image from its registry, so it needs no access to Docker."""
    args = ["docker", "run", "--rm", "-v", f"{CACHE}:/root/.cache/trivy", trivy, "image", "--image-src", "remote",
            "--platform", "linux/amd64", "--scanners", "vuln", "--severity", "CRITICAL", "--skip-db-update",
            "--skip-java-db-update", "--cache-backend", "memory", "--disable-telemetry", "--skip-version-check",
            "--timeout", "15m", "--quiet", "--format", "json", ref]
    for attempt in (1, 2):
        r = run(*args)
        if r.returncode == 0:
            return json.loads(r.stdout)
    return r.stderr.strip()[-400:] or "no output"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--issue", action="store_true", help="open or update the GitHub issue")
    write = parser.parse_args().issue

    images = stack_images()
    trivy = next(i for i in images if image_name(i) == "aquasec/trivy")
    for db in ("--download-db-only", "--download-java-db-only"):
        must("docker", "run", "--rm", "-v", f"{CACHE}:/root/.cache/trivy", trivy, "image", db, "--quiet")

    current, unchecked, failed = {}, [], []
    with ThreadPoolExecutor(3) as pool:
        for ref, report in zip(images, pool.map(lambda i: scan(trivy, i), images)):
            if isinstance(report, str):
                failed.append(f"{ref}: {report}")
                continue
            rows = findings(ref, report)
            if not report.get("Results"):
                unchecked.append(ref.split("@")[0])
            print(f"{len(rows):4} {ref.split('@')[0]}{'' if report.get('Results') else ' (not checked)'}")
            merge(current, rows)
    if failed:  # a missing result must not look like a fixed problem
        sys.exit("FAILED to scan:\n" + "\n".join(failed))

    issue = None
    if write:
        found = json.loads(must("gh", "issue", "list", "--label", LABEL, "--state", "all", "--limit", "1",
                                "--author", "app/github-actions", "--json", "number,state,body"))
        issue = found[0] if found else None
    actions = plan(current, unchecked, issue)
    if not actions:
        print("Nothing new to report.")
    for action, text in actions:
        if not write:
            print(f"\n--- would {action} ---\n{text}")
        elif action == "create":
            must("gh", "label", "create", LABEL, "--force", "--description", "Weekly image scan")
            print(must("gh", "issue", "create", "--title", TITLE, "--label", LABEL, "--body-file", "-", input=text))
        elif action == "close":
            must("gh", "issue", "close", str(issue["number"]), "--comment", text)
        else:
            must("gh", "issue", action, str(issue["number"]), "--body-file", "-", input=text)
        if write:
            print(f"issue: {action}")


if __name__ == "__main__":
    main()
