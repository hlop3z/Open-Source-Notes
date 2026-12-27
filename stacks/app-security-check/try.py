# /// script
# requires-python = ">=3.11"
# ///
"""Plant known problems in a throwaway app and check that the scans find them.

Usage: uv run try.py
The app is made in a temporary folder and deleted afterwards. Its key is random
and belongs to nobody.
"""

import json
import os
import secrets
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(label, ok, detail=""):
    print(f"{'ok    ' if ok else 'FAILED'} {label} {detail}")
    if not ok:
        sys.exit(1)


def git(repo, *args):
    subprocess.run(["git", "-c", "user.name=Sample", "-c", "user.email=sample@example.com",
                    "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args],
                   cwd=repo, check=True, capture_output=True)


def scan(service, repo, extra):
    """Run a service with its own command from docker-compose.yml, as JSON."""
    env = os.environ | {"TARGET": repo.as_posix()}
    compose = ["docker", "compose", "-f", str(HERE / "docker-compose.yml")]
    config = json.loads(subprocess.run(
        [*compose, "--profile", "scan", "config", "--format", "json"],
        env=env, capture_output=True, text=True, check=True).stdout)
    command = config["services"][service]["command"]
    out = subprocess.run([*compose, "run", "--rm", "-T", service, *command[:-1], *extra, command[-1]],
                         env=env, capture_output=True, text=True, encoding="utf-8", timeout=280)
    try:
        return out.returncode, json.loads(out.stdout)
    except json.JSONDecodeError:
        sys.exit(f"FAILED: {service} gave no report ({out.returncode}): {out.stderr[-800:]}")


def scan_all(repo):
    with ThreadPoolExecutor() as pool:
        packages = pool.submit(scan, "packages", repo, ["--quiet", "--format", "json"])
        leaks = pool.submit(scan, "secrets", repo, ["--log-level", "error", "--verbose=false",
                                                    "--report-format", "json", "--report-path", "-"])
        # Shares a cache with the package scan, so it waits its turn.
        packages_result = packages.result()
        setup = scan("setup", repo, ["--quiet", "--format", "json"])
        return packages_result, setup, leaks.result()


def found(report, kind, name):
    return {x[name] for r in report.get("Results") or [] for x in r.get(kind) or []}


APP = """from flask import Flask, jsonify

app = Flask(__name__)
INVOICES = {1: {"owner": "ana", "total": 100}, 2: {"owner": "ben", "total": 900}}


@app.get("/invoices/<int:number>")
def invoice(number):
    # Planted flaw: anyone can read anyone's invoice.
    return jsonify(INVOICES[number])
"""
BAD_DOCKERFILE = 'FROM python:3.13-slim\nCOPY . /app\nCMD ["python", "/app/app.py"]\n'
GOOD_DOCKERFILE = BAD_DOCKERFILE.replace("CMD", "USER 1000\nCMD")

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    bad, good = Path(folder) / "bad", Path(folder) / "good"
    for repo in (bad, good):
        repo.mkdir()
        git(repo, "init", "-q")
        (repo / "app.py").write_text(APP, encoding="utf-8")

    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
    key = "AKIA" + "".join(secrets.SystemRandom().sample(alphabet, 16))
    (bad / "requirements.txt").write_text("PyYAML==5.3\n", encoding="utf-8")
    (bad / "Dockerfile").write_text(BAD_DOCKERFILE, encoding="utf-8")
    (bad / "settings.py").write_text(f'AWS_KEY = "{key}"\n', encoding="utf-8")
    git(bad, "add", ".")
    git(bad, "commit", "-qm", "first version")
    (bad / "settings.py").unlink()
    git(bad, "commit", "-qam", "remove the key")

    (good / "Dockerfile").write_text(GOOD_DOCKERFILE, encoding="utf-8")
    git(good, "add", ".")
    git(good, "commit", "-qm", "clean version")

    (code, packages), (setup_code, setup), (leak_code, leaks) = scan_all(bad)
    cves = found(packages, "Vulnerabilities", "VulnerabilityID")
    check("vulnerable package found", code == 1 and "CVE-2020-14343" in cves, f"PyYAML 5.3: {sorted(cves)}")
    titles = found(setup, "Misconfigurations", "Title")
    check("container running as root found", setup_code == 1 and any("root" in t for t in titles), str(sorted(titles)))
    check("deleted key found in the history", leak_code == 1 and len(leaks) == 1, leaks[0]["RuleID"] if leaks else "")
    check("report hides the key itself", key not in json.dumps(leaks))
    everything = json.dumps([packages, setup, leaks])
    check("missing login check NOT found, as expected: scans can't judge this", "app.py" not in everything)

    (code, _), (setup_code, _), (leak_code, _) = scan_all(good)
    check("clean app raises no alarms", (code, setup_code, leak_code) == (0, 0, 0))

    # The same old package without an exact version passes, because it is never checked.
    (good / "requirements.txt").write_text("PyYAML<=5.3\n", encoding="utf-8")
    code, report = scan("packages", good, ["--quiet", "--format", "json"])
    check("package without an exact version passes unchecked", code == 0 and not report.get("Results"))
