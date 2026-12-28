# /// script
# requires-python = ">=3.11"
# ///
"""Give the agent a task: uv run deliver.py task.md

The first line of the file becomes the title. It ends with a pull request for you to read.
"""

import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = """You are working in a copy of a repository, in the current folder. There is no internet.
Do the task below. Run the tests with: {command}
Add tests for what you change. Don't remove or loosen existing tests. Change nothing the task doesn't need.
Finish when all tests pass, or say what is unfinished.

# Task
{task}"""


def settings() -> dict[str, str]:
    lines = (HERE / ".env").read_text(encoding="utf-8").splitlines()
    return dict(line.split("=", 1) for line in lines if "=" in line and not line.startswith("#"))


def run(service: str, *args: str, text: str = "") -> subprocess.CompletedProcess:
    return subprocess.run(["docker", "compose", "run", "--rm", "-T", service, *args], cwd=HERE, input=text,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def must(r: subprocess.CompletedProcess) -> str:
    if r.returncode:
        sys.exit(r.stdout[-1500:] + r.stderr[-1500:])
    return r.stdout.strip()


def check() -> dict[str, dict]:
    """Tests and scan of what is in the source volume."""
    tested = run("test")
    try:
        checks = json.loads(tested.stdout)
    except ValueError:
        checks = {"Tests": {"ok": False, "output": (tested.stdout + tested.stderr)[-2000:]}}
    scan = run("scan")
    checks["No leaked passwords or vulnerable packages"] = {"ok": scan.returncode == 0, "output": (scan.stdout + scan.stderr)[-3000:]}
    return checks


def review(task: str) -> dict:
    r = run("review", text=task)
    try:
        answer = json.loads(r.stdout)
    except ValueError:
        return {"note": "it failed, so nobody but you has read this change.", "findings": [], "error": (r.stdout + r.stderr)[-1500:]}
    findings = answer["comments"]
    complete = r.returncode == 0 and answer["status"] in ("success", "complete", "completed")
    return {"note": f"{len(findings)} finding(s)." + ("" if complete else " It didn't finish, so parts may be unread."), "findings": findings}


def deliver(task: str) -> dict:
    env = settings()
    title = task.strip().splitlines()[0].lstrip("# ").strip()[:100]
    branch = "task-" + re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40] + time.strftime("-%m%d%H%M%S")
    must(run("submit", "fetch"))
    prompt, pull = RULES.format(command=env["TEST_COMMAND"], task=task), None
    for attempt in range(int(env["REPAIRS"]) + 1):
        print(f"{'Writing' if not attempt else f'Repair {attempt}'}...", flush=True)
        worked = run("agent", text=prompt)
        sent = run("submit", "submit", branch, title)
        if sent.returncode:
            reason = (sent.stdout + sent.stderr).strip().splitlines()[-1]
            if pull is None:
                return {"pull": None, "ok": False, "reason": reason, "agent": (worked.stdout + worked.stderr)[-2000:]}
            print(f"Stopped: {reason}")
            break
        pull = int(sent.stdout.strip())
        print("Checking...", flush=True)
        checks = check()
        ok = all(c["ok"] for c in checks.values())
        result = {"pull": pull, "ok": ok, "checks": checks, "attempts": attempt + 1,
                  "review": review(task) if ok else {"note": "skipped, because checks failed.", "findings": []}}
        must(run("report", text=json.dumps(result)))
        if ok and not result["review"]["findings"]:
            break
        problems = [f"{name}:\n{c['output']}" for name, c in checks.items() if not c["ok"]]
        problems += [f"A reviewer says about {f['path']} line {f['start_line']}: {f['content']}" for f in result["review"]["findings"]]
        prompt = (RULES.format(command=env["TEST_COMMAND"], task=task)
                  + "\n\n# Your change so far has these problems. Fix the real ones; a reviewer can be wrong.\n" + "\n\n".join(problems))
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    done = deliver(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if done["pull"] is None:
        sys.exit(f"No change was submitted: {done['reason']}\n{done['agent']}")
    print(f"{'Checks passed' if done['ok'] else 'CHECKS FAILED'}. Review: {done['review']['note']}")
    print(f"Read it, then approve and merge: http://localhost:8260/maintainer/{settings()['REPO']}/pulls/{done['pull']}")
