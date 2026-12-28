# /// script
# requires-python = ">=3.11"
# ///
"""Start the stack, create the accounts and protect the repository. Safe to run again.

Usage: uv run setup.py
"""

import base64
import json
import re
import secrets
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = HERE / ".env"
API = "http://127.0.0.1:8260/api/v1"


def settings() -> dict[str, str]:
    return dict(line.split("=", 1) for line in ENV.read_text(encoding="utf-8").splitlines() if "=" in line and not line.startswith("#"))


def save(name: str, value: str) -> None:
    ENV.write_text(re.sub(rf"^{name}=.*$", f"{name}={value}", ENV.read_text(encoding="utf-8"), flags=re.MULTILINE), encoding="utf-8", newline="\n")


def compose(*args: str, fail: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["docker", "compose", *args], cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if fail and r.returncode:
        sys.exit(f"docker compose {' '.join(args[:3])} failed:\n{(r.stdout + r.stderr)[-1500:]}")
    return r


def call(method: str, path: str, body: object = None, token: str = "") -> tuple[int, object]:
    """The Gitea API, as maintainer unless a token is given."""
    login = base64.b64encode(f"maintainer:{settings()['MAINTAINER_PASSWORD']}".encode()).decode()
    request = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Content-Type": "application/json", "Authorization": f"token {token}" if token else f"Basic {login}"})
    try:
        with urllib.request.urlopen(request, timeout=30) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")


def must(result: tuple[int, object]) -> object:
    if result[0] >= 400:
        sys.exit(f"Gitea refused: {result}")
    return result[1]


def protection(env: dict[str, str]) -> dict:
    return {
        "rule_name": "main", "branch_name": "main",
        "enable_push": False,  # nobody pushes to main directly
        "enable_merge_whitelist": True, "merge_whitelist_usernames": ["maintainer"],
        "enable_approvals_whitelist": True, "approvals_whitelist_username": ["maintainer"],
        "required_approvals": 1, "dismiss_stale_approvals": True, "block_on_rejected_reviews": True,
        "enable_status_check": True, "status_check_contexts": ["checks"],
        "block_admin_merge_override": True, "protected_file_patterns": env["PROTECTED_FILES"],
    }


def prepare_repo(env: dict[str, str]) -> None:
    """Create the repository if needed, give each account its rights, and protect main."""
    repo = f"/repos/maintainer/{env['REPO']}"
    if call("GET", repo)[0] == 404:
        must(call("POST", "/user/repos", {"name": env["REPO"], "private": True, "default_branch": "main"}))
        files = [{"operation": "create", "path": p.relative_to(HERE / "sample").as_posix(), "content": base64.b64encode(p.read_bytes().replace(b"\r\n", b"\n")).decode()}
                 for p in sorted((HERE / "sample").rglob("*")) if p.is_file() and "__pycache__" not in p.parts]
        must(call("POST", f"{repo}/contents", {"files": files, "message": "Sample project", "branch": "main"}))
    # The agent may only read. It works from its own copy, so it can't fake results here.
    must(call("PUT", f"{repo}/collaborators/agent", {"permission": "read"}))
    must(call("PUT", f"{repo}/collaborators/checker", {"permission": "write"}))
    if call("GET", f"/repos/agent/{env['REPO']}")[0] == 404:
        must(call("POST", f"{repo}/forks", {}, env["AGENT_TOKEN"]))
    rule = protection(env)
    status, _ = call("GET", f"{repo}/branch_protections/main")
    now = must(call("PATCH", f"{repo}/branch_protections/main", rule) if status == 200 else call("POST", f"{repo}/branch_protections", rule))
    wrong = [key for key, value in rule.items() if now.get(key) != value]
    if wrong:
        sys.exit(f"Gitea didn't accept these protections: {wrong}")


def main() -> None:
    if not ENV.exists():
        ENV.write_text((HERE / ".env.example").read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
        save("MAINTAINER_PASSWORD", secrets.token_urlsafe(18))
    compose("--profile", "run", "build")
    compose("up", "-d", "--wait", "gitea")
    env = settings()
    gitea = ("exec", "-T", "gitea", "gitea", "admin", "user")
    if call("GET", "/user")[0] != 200:
        compose(*gitea, "create", "--admin", "--username", "maintainer", "--email", "maintainer@example.com",
                "--password", env["MAINTAINER_PASSWORD"], "--must-change-password=false")
    for name in ("agent", "checker"):
        if not env[f"{name.upper()}_TOKEN"]:
            compose(*gitea, "create", "--username", name, "--email", f"{name}@example.com", "--random-password", "--must-change-password=false")
            made = compose(*gitea, "generate-access-token", "--username", name, "--token-name", "stack", "--raw",
                           "--scopes", "write:repository,write:issue")
            save(f"{name.upper()}_TOKEN", made.stdout.strip().splitlines()[-1])
    prepare_repo(settings())
    print("Ready: http://localhost:8260 (sign in as maintainer; the password is in .env)")


if __name__ == "__main__":
    main()
