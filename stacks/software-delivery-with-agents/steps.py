"""The trusted steps. They handle files the agent wrote, but never run them, except in "test".

Runs inside containers; see docker-compose.yml. Commands: fetch, submit, test, report.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.error
import urllib.request
from io import BytesIO
from pathlib import Path

FORGE = "http://gitea:3000"
WORK, SOURCE = Path("/workspace"), Path("/source")
MAX_FILES, MAX_BYTES = 5000, 20_000_000


def api(method: str, path: str, body: object = None) -> dict:
    request = urllib.request.Request(f"{FORGE}/api/v1{path}", method=method, data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Authorization": f"token {os.environ['TOKEN']}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {path}: {e.code} {e.read()[:300].decode(errors='replace')}")


def git(*args: str, check: bool = True, raw: bool = False):
    """Git in /source, with the token passed through the environment so it never reaches a file."""
    env = {"PATH": os.environ["PATH"], "HOME": "/tmp", "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"}
    if token := os.environ.get("TOKEN"):
        env |= {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": f"http.{FORGE}/.extraHeader", "GIT_CONFIG_VALUE_0": f"Authorization: token {token}"}
    r = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args], cwd=SOURCE, env=env, capture_output=True)
    if check and r.returncode:
        sys.exit(f"git {args[0]} failed: {r.stderr.decode(errors='replace')[-500:]}")
    return r.stdout if raw else r.stdout.decode(errors="replace").strip()


def empty(folder: Path) -> None:
    for item in folder.iterdir():
        shutil.rmtree(item) if item.is_dir() and not item.is_symlink() else item.unlink()


def fetch() -> None:
    """A clean copy of main in /source, and its files without any history or settings in /workspace."""
    empty(SOURCE)
    empty(WORK)
    git("clone", "-q", f"{FORGE}/maintainer/{os.environ['REPO']}.git", ".")
    with tarfile.open(fileobj=BytesIO(git("archive", "main", raw=True))) as files:
        files.extractall(WORK, filter="data")


def agent_files() -> dict[str, tuple[bytes, bool]]:
    """What the agent left. Its own git folder is ignored: settings in there can run programs."""
    found, size = {}, 0
    for folder, names, files in os.walk(WORK, followlinks=False):
        for name in list(names):
            if name.lower() == ".git":
                names.remove(name)
            elif (Path(folder) / name).is_symlink():
                sys.exit(f"Refused: {Path(folder, name)} is a link to another place")
        for name in files:
            path = Path(folder, name)
            if name.lower() == ".git":
                continue
            if path.is_symlink() or not path.is_file():
                sys.exit(f"Refused: {path} is not an ordinary file")
            size += path.stat().st_size
            if size > MAX_BYTES or len(found) >= MAX_FILES:
                sys.exit("Refused: the change is too large to review")
            found[str(path.relative_to(WORK))] = path.read_bytes(), bool(path.stat().st_mode & 0o100)
    return found


def submit(branch: str, title: str) -> None:
    files = agent_files()
    if git("branch", "--show-current") != branch:
        git("checkout", "-q", "-B", branch)
    for item in SOURCE.iterdir():
        if item.name != ".git":
            shutil.rmtree(item) if item.is_dir() and not item.is_symlink() else item.unlink()
    for name, (data, executable) in files.items():
        target = SOURCE / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        target.chmod(0o755 if executable else 0o644)
    git("add", "-A")
    if not git("status", "--porcelain"):
        sys.exit("Nothing changed")
    git("-c", "user.name=agent", "-c", "user.email=agent@example.com", "commit", "-qm", title)
    repo = os.environ["REPO"]
    git("push", "-qf", f"{FORGE}/agent/{repo}.git", branch)
    existing = [p for p in api("GET", f"/repos/maintainer/{repo}/pulls?state=open&limit=50") if p["head"]["ref"] == branch]
    pull = existing[0] if existing else api("POST", f"/repos/maintainer/{repo}/pulls", {
        "title": title, "head": f"agent:{branch}", "base": "main", "body": "Written by a coding agent. Read all of it before you merge."})
    print(pull["number"])


def run_tests(folder: Path) -> tuple[bool, str]:
    try:
        r = subprocess.run(os.environ["TEST_COMMAND"], shell=True, cwd=folder, capture_output=True, text=True, errors="replace", timeout=300)
    except subprocess.TimeoutExpired:
        return False, "The tests took longer than 5 minutes."
    output = r.stdout + r.stderr
    if r.returncode == 0 and not re.search(os.environ["TEST_PASSED"], output, re.MULTILINE):
        return False, f"The tests ended without saying that they passed. {output[-2000:]}"
    return r.returncode == 0, output[-3000:]


def test() -> None:
    """Run the change's own tests, then main's tests against it, so loosened tests are noticed."""
    new, old, folder = Path("/tmp/new"), Path("/tmp/old"), os.environ["TEST_FOLDER"]
    for copy in (new, old):
        shutil.copytree(SOURCE, copy, ignore=shutil.ignore_patterns(".git"))
    shutil.rmtree(old / folder, ignore_errors=True)
    with tarfile.open(fileobj=BytesIO(git("archive", "main", folder, raw=True))) as files:
        files.extractall(old, filter="data")
    results = {name: run_tests(where) for name, where in (("Its own tests", new), ("The tests from main", old))}
    print(json.dumps({name: {"ok": ok, "output": output} for name, (ok, output) in results.items()}))


def loosened(folder: str) -> list[str]:
    """Test lines the change removed or edited, and tests it skips."""
    notes = []
    for line in git("diff", "--unified=0", "main...HEAD", "--", folder).splitlines():
        if re.match(r"-(?!--)", line) and re.search(r"assert|expect|def test|raises", line):
            notes.append(f"removed: `{line[1:].strip()[:120]}`")
        elif re.match(r"\+(?!\+\+)", line) and re.search(r"skip|xfail|\.only\(", line):
            notes.append(f"skips: `{line[1:].strip()[:120]}`")
    return notes


def report() -> None:
    """Post the results, given as JSON on standard input."""
    data, repo = json.load(sys.stdin), f"/repos/maintainer/{os.environ['REPO']}"
    lines = [f"**{'Checks passed' if data['ok'] else 'Checks failed'}** for {git('rev-parse', '--short', 'HEAD')}", ""]
    lines += [f"- {'✅' if c['ok'] else '❌'} {name}" for name, c in data["checks"].items()]
    if notes := loosened(os.environ["TEST_FOLDER"]):
        lines += ["", "**Tests were changed. Check that this is right:**", *[f"- {n}" for n in notes[:20]]]
    lines += ["", f"**Review by a separate AI session:** {data['review']['note']}"]
    lines += [f"- `{f['path']}:{f['start_line']}` {f['content'][:1000]}" for f in data["review"]["findings"]]
    lines += ["", "This review misses problems and invents others. Read the whole change yourself."]
    api("POST", f"{repo}/issues/{data['pull']}/comments", {"body": "\n".join(lines)})
    api("POST", f"{repo}/statuses/{git('rev-parse', 'HEAD')}", {"context": "checks", "state": "success" if data["ok"] else "failure",
                                                                  "description": "Tests and scan passed" if data["ok"] else "Tests or scan failed"})


if __name__ == "__main__":
    {"fetch": fetch, "submit": submit, "test": test, "report": report}[sys.argv[1]](*sys.argv[2:])
