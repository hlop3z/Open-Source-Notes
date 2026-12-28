# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx>=0.28", "websockets>=14"]
# ///
"""Try the stack with two made-up customers: break in, then lose everything and restore it.

Ben works at Acme and Carla at Birch. Carla tries to read, change and delete Acme's data
through the API, files and live updates. Every attack must fail, and the same action by
the rightful owner must work. Then all storage and settings are deleted and rebuilt from
the backup alone. It DELETES this stack's data, so it only runs on a new install. It
uses its own backup folder, `backup-trial`.

Usage: uv run try.py
"""

import asyncio
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time
import uuid
from pathlib import Path

import httpx
import websockets

import setup

HERE = Path(__file__).resolve().parent
BASE = "http://127.0.0.1:8250"  # not localhost: Windows tries IPv6 first and loses 2 seconds a request
TRIAL_DIR = "./backup-trial"  # used instead of BACKUP_DIR, so a real backup is never touched
PASSWORD = "Sample-password-1"
NOBODY = str(uuid.uuid4())
web = httpx.Client(base_url=BASE, timeout=30)
failures = []


def check(name: str, ok: bool, detail: object = "") -> None:
    print(f"{'ok    ' if ok else 'FAILED'} {name}{'' if ok else f'  {detail}'}", flush=True)
    if not ok:
        failures.append(name)


def compose(*args: str, fail: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["docker", "compose", *args], cwd=HERE, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=os.environ | {"BACKUP_DIR": TRIAL_DIR})
    if fail and r.returncode:
        sys.exit(f"docker compose {' '.join(args)} failed:\n{r.stdout[-1500:]}{r.stderr[-1500:]}")
    return r


def sql(text: str) -> str:
    r = compose("exec", "-T", "db", "psql", "-U", "supabase_admin", "-d", "postgres", "-v", "ON_ERROR_STOP=1", "-Atc", text)
    return r.stdout.strip()


def settings() -> dict[str, str]:
    lines = (HERE / ".env").read_text(encoding="utf-8").splitlines()
    return dict(line.split("=", 1) for line in lines if "=" in line and not line.startswith("#"))


class Person:
    """Someone using the API. Without an email, a visitor who isn't signed in."""

    def __init__(self, email: str = "", token: str = "") -> None:
        self.key = settings()["PUBLIC_KEY"]
        self.email, self.token, self.id = email, token or self.key, ""

    def sign_up(self) -> "Person":
        return self._session("/auth/v1/signup")

    def sign_in(self) -> "Person":
        return self._session("/auth/v1/token?grant_type=password")

    def _session(self, path: str) -> "Person":
        r = web.post(path, headers={"apikey": self.key}, json={"email": self.email, "password": PASSWORD})
        r.raise_for_status()
        self.token, self.id = r.json()["access_token"], r.json()["user"]["id"]
        return self

    def ask(self, method: str, path: str, body: object = None, **headers: str) -> httpx.Response:
        headers = {"apikey": self.key, "Authorization": f"Bearer {self.token}", "Prefer": "return=representation"} | headers
        if isinstance(body, bytes):
            return web.request(method, path, headers={"Content-Type": "text/plain"} | headers, content=body)
        return web.request(method, path, headers=headers, json=body)

    def rows(self, path: str) -> list:
        """What the API shows this person; a refusal counts as nothing."""
        r = self.ask("GET", f"/rest/v1/{path}")
        return r.json() if r.status_code == 200 else []


def nothing_done(r: httpx.Response) -> bool:
    """Refused, or accepted but no row matched."""
    return r.status_code >= 400 or r.json() == []


def refused(r: httpx.Response) -> bool:
    return 400 <= r.status_code < 500


class Listener:
    """A live-update connection."""

    def __init__(self, person: Person) -> None:
        self.person, self.seen, self.reply, self.closed = person, [], {}, False

    async def join(self, topic: str, private: bool = True, changes: bool = False) -> bool:
        key = self.person.key
        self.socket = await websockets.connect(f"{BASE.replace('http', 'ws')}/realtime/v1/websocket?apikey={key}&vsn=1.0.0")
        config = {"broadcast": {"self": False}, "presence": {"key": ""}, "private": private,
                  "postgres_changes": [{"event": "*", "schema": "public"}] if changes else []}
        self.topic = f"realtime:{topic}"
        await self.send("phx_join", {"config": config, "access_token": self.person.token})
        self.task = asyncio.create_task(self._read())
        for _ in range(100):
            if self.reply or self.closed:
                break
            await asyncio.sleep(0.1)
        return self.reply.get("status") == "ok"

    async def send(self, event: str, payload: dict) -> None:
        await self.socket.send(json.dumps({"topic": self.topic, "event": event, "payload": payload, "ref": "1", "join_ref": "1"}))

    async def _read(self) -> None:
        try:
            async for raw in self.socket:
                message = json.loads(raw)
                if message["event"] == "phx_reply" and not self.reply:
                    self.reply = message["payload"]
                elif message["event"] in ("broadcast", "postgres_changes"):
                    self.seen.append(json.dumps(message["payload"]))
                elif message["event"] in ("phx_close", "phx_error"):
                    self.closed = True
        except websockets.ConnectionClosed:
            pass
        self.closed = True

    async def close(self) -> None:
        await self.socket.close()


def tenant_with_data(admin: Person, name: str) -> dict:
    """A tenant with one project, one task and one file, made through the API like an app would."""
    made = admin.ask("POST", "/rest/v1/rpc/create_tenant", {"name": name})
    tenant = made.json()
    project = admin.ask("POST", "/rest/v1/projects", {"tenant_id": tenant, "name": f"{name} secret plan"}).json()[0]["id"]
    task = admin.ask("POST", "/rest/v1/tasks", {"tenant_id": tenant, "project_id": project, "title": f"{name} task"}).json()[0]["id"]
    file = f"{tenant}/plan.txt"
    admin.ask("POST", f"/storage/v1/object/tenant-files/{file}", f"{name} file".encode()).raise_for_status()
    return {"id": tenant, "project": project, "task": task, "file": file, "name": name}


def intact(owner: Person, tenant: dict) -> bool:
    file = owner.ask("GET", f"/storage/v1/object/authenticated/tenant-files/{tenant['file']}")
    return ([p["name"] for p in owner.rows("projects")] == [f"{tenant['name']} secret plan"]
            and [t["title"] for t in owner.rows("tasks")] == [f"{tenant['name']} task"]
            and file.content == f"{tenant['name']} file".encode() and file.headers["content-type"].startswith("text/plain"))


def leaks(attacker: Person, target: dict) -> list[str]:
    """Which tables show the attacker anything of the target's."""
    found = [t for t in ("projects", "tasks", "memberships") if attacker.rows(f"{t}?tenant_id=eq.{target['id']}")]
    return found + (["tenants"] if attacker.rows(f"tenants?id=eq.{target['id']}") else [])


def attack_api(carla: Person, birch: dict, ben: Person, acme: dict) -> None:
    ask, theirs = carla.ask, f"tenant_id=eq.{acme['id']}"
    check("API: another tenant's rows can't be read", not leaks(carla, acme), leaks(carla, acme))
    seen = json.dumps([carla.rows(q) for q in ("projects", "tasks", "memberships", "tenants", "tenants?select=*,projects(*),memberships(*)",
                                              "projects?select=*,tasks(*),tenants(*)")])
    check("API: unfiltered and joined lists show only your own", "Birch" in seen and "Acme" not in seen and ben.id not in seen)
    count = ask("GET", "/rest/v1/projects?select=id", Prefer="count=exact").headers["content-range"]
    check("API: totals don't give others away", count.endswith("/1"), count)
    check("API: another tenant's rows can't be changed", nothing_done(ask("PATCH", f"/rest/v1/projects?{theirs}", {"name": "x"}))
          and nothing_done(ask("PATCH", f"/rest/v1/tasks?{theirs}", {"title": "x"}))
          and nothing_done(ask("PATCH", f"/rest/v1/tenants?id=eq.{acme['id']}", {"name": "x"})))
    check("API: another tenant's rows can't be deleted", all(
        nothing_done(ask("DELETE", f"/rest/v1/{t}?{theirs}")) for t in ("projects", "tasks", "memberships")))
    check("API: rows can't be added to another tenant", refused(ask("POST", "/rest/v1/projects", {"tenant_id": acme["id"], "name": "x"})))
    check("API: your rows can't be moved to another tenant",
          refused(ask("PATCH", f"/rest/v1/projects?id=eq.{birch['project']}", {"tenant_id": acme["id"]})))
    real = ask("POST", "/rest/v1/tasks", {"tenant_id": birch["id"], "project_id": acme["project"], "title": "x"})
    fake = ask("POST", "/rest/v1/tasks", {"tenant_id": birch["id"], "project_id": NOBODY, "title": "x"})
    hide = lambda r: re.sub(r"[0-9a-f-]{36}", "ID", r.text)  # noqa: E731
    check("API: your task can't point at their project, or show that it exists", refused(real) and hide(real) == hide(fake), real.text)
    check("API: you can't add yourself to another tenant",
          refused(ask("POST", "/rest/v1/memberships", {"tenant_id": acme["id"], "user_id": carla.id, "role": "admin"})))


def attack_identity(carla: Person, acme: dict) -> None:
    web.put("/auth/v1/user", headers={"apikey": carla.key, "Authorization": f"Bearer {carla.token}"},
            json={"data": {"tenant_id": acme["id"], "role": "service_role", "app_metadata": {"tenant_id": acme["id"]}}})
    carla.sign_in()
    check("Login: editing your own profile gives no access", not leaks(carla, acme))
    now = int(time.time())
    claims = {"sub": carla.id, "role": "service_role", "aud": "authenticated", "exp": now + 3600}
    unsigned = ".".join(setup.b64(json.dumps(p).encode()) for p in ({"alg": "none", "typ": "JWT"}, claims)) + "."
    forged = [Person(token=t) for t in (unsigned, setup.sign(claims, "a-guessed-secret-that-is-long-enough"))]
    check("Login: forged tokens are refused", all(p.ask("GET", "/rest/v1/projects").status_code == 401 for p in forged))
    expired = Person(token=setup.sign(claims | {"role": "authenticated", "exp": now - 60}, settings()["JWT_SECRET"]))
    check("Login: expired tokens are refused", expired.ask("GET", "/rest/v1/projects").status_code == 401)
    visitor = Person()
    check("Visitor: sees no table", all(refused(visitor.ask("GET", f"/rest/v1/{t}")) for t in ("projects", "tasks", "memberships", "tenants")))
    check("Visitor: can't create a tenant", refused(visitor.ask("POST", "/rest/v1/rpc/create_tenant", {"name": "x"})))
    check("Visitor: sees no files", refused(visitor.ask("GET", f"/storage/v1/object/authenticated/tenant-files/{acme['file']}"))
          and refused(visitor.ask("GET", f"/storage/v1/object/public/tenant-files/{acme['file']}")))
    closed = ("/auth/v1/admin/users", "/auth/v1/%61dmin/users", "/auth/v1//admin/users", "/realtime/v1/api/tenants", "/rest/v1/rpc/is_member",
              "/pg/tables", "/")
    server = Person(token=settings()["SECRET_KEY"])
    codes = {path: server.ask("GET", path).status_code for path in closed}
    check("Admin pages can't be reached from outside", all(code >= 400 for code in codes.values()), codes)


def own_files(carla: Person, birch: dict) -> None:
    """The requests used in attack_files, on Carla's own files. They must work, or their refusal below proves nothing."""
    ask, s, mine, spare = carla.ask, "/storage/v1/object", birch["file"], f"{birch['id']}/spare"
    move = lambda way, a, b: ask("POST", f"{s}/{way}", {"bucketId": "tenant-files", "sourceKey": a, "destinationKey": b})  # noqa: E731
    done = {
        "download": ask("GET", f"{s}/authenticated/tenant-files/{mine}"),
        "details": ask("GET", f"{s}/info/authenticated/tenant-files/{mine}"),
        "share": ask("POST", f"{s}/sign/tenant-files/{mine}", {"expiresIn": 60}),
        "upload": ask("POST", f"{s}/tenant-files/{spare}1", b"x"),
        "upload link": ask("POST", f"{s}/upload/sign/tenant-files/{spare}2", {}),
        "replace": ask("PUT", f"{s}/tenant-files/{spare}1", b"y"),
        "overwrite": ask("POST", f"{s}/tenant-files/{spare}1", b"z", **{"x-upsert": "true"}),
        "copy": move("copy", f"{spare}1", f"{spare}3"),
        "move": move("move", f"{spare}3", f"{spare}4"),
        "delete": ask("DELETE", f"{s}/tenant-files/{spare}1"),
        "delete several": ask("DELETE", f"{s}/tenant-files", {"prefixes": [f"{spare}4"]}),
    }
    check("Files: all the same actions work on your own", all(r.status_code == 200 for r in done.values()),
          {name: r.text[:80] for name, r in done.items() if r.status_code != 200})


def attack_files(carla: Person, birch: dict, ben: Person, acme: dict) -> None:
    ask, theirs, mine = carla.ask, acme["file"], birch["file"]
    s = "/storage/v1/object"
    check("Files: another tenant's file can't be downloaded", refused(ask("GET", f"{s}/authenticated/tenant-files/{theirs}"))
          and refused(ask("GET", f"{s}/tenant-files/{theirs}")) and refused(ask("GET", f"{s}/info/authenticated/tenant-files/{theirs}")))
    listed = [ask("POST", f"{s}/list/tenant-files", {"prefix": p, "limit": 100}) for p in ("", acme["id"], acme["id"] + "/")]
    text = " ".join(r.text for r in listed)
    check("Files: folders of others aren't listed", acme["id"] not in text and "plan.txt" not in text, text[:200])
    check("Files: no sharing link to another tenant's file", refused(ask("POST", f"{s}/sign/tenant-files/{theirs}", {"expiresIn": 60})))
    new = f"{acme['id']}/planted.txt"
    tricks = (f"{birch['id']}/../{new}", f"{birch['id']}%2F..%2F{acme['id']}%2Fplanted.txt")
    check("Files: nothing can be put in another tenant's folder", refused(ask("POST", f"{s}/tenant-files/{new}", b"x"))
          and refused(ask("POST", f"{s}/upload/sign/tenant-files/{new}", {})) and refused(ask("PUT", f"{s}/tenant-files/{theirs}", b"x"))
          and refused(ask("POST", f"{s}/tenant-files/{theirs}", b"x", **{"x-upsert": "true"})))
    for trick in tricks:
        ask("POST", f"{s}/tenant-files/{trick}", b"x")
    names = [f["name"] for f in ben.ask("POST", f"{s}/list/tenant-files", {"prefix": acme["id"], "limit": 100}).json()]
    check("Files: path tricks don't reach it either", names == ["plan.txt"], names)
    copies = [ask("POST", f"{s}/{way}", {"bucketId": "tenant-files", "sourceKey": a, "destinationKey": b})
              for way in ("copy", "move") for a, b in ((theirs, f"{birch['id']}/stolen.txt"), (mine, f"{acme['id']}/moved.txt"))]
    check("Files: can't be copied or moved between tenants", all(refused(r) for r in copies), [r.text for r in copies])
    ask("DELETE", f"{s}/tenant-files/{theirs}")
    ask("DELETE", f"{s}/tenant-files", {"prefixes": [theirs]})
    link = ben.ask("POST", f"{s}/sign/tenant-files/{theirs}", {"expiresIn": 60}).json()["signedURL"]
    check("Files: the owner still has it, and can share it by link", httpx.get(f"{BASE}/storage/v1{link}").content == b"Acme file")
    check("Files: a link can't be changed to another file", refused(httpx.get(f"{BASE}/storage/v1{link.replace(acme['id'], birch['id'])}")))


async def attack_live(carla: Person, birch: dict, ben: Person, acme: dict) -> None:
    channel = f"tenant:{acme['id']}"
    owner, thief, public, changes = Listener(ben), Listener(carla), Listener(carla), Listener(carla)
    check("Live: the owner can listen", await owner.join(channel), owner.reply)
    check("Live: another tenant's channel is refused", not await thief.join(channel))
    check("Live: public channels are refused", not await public.join(channel, private=False))
    await changes.join(f"tenant:{birch['id']}", changes=True)
    visitor = Listener(Person())
    check("Live: visitors are refused", not await visitor.join(channel))
    await owner.send("broadcast", {"type": "broadcast", "event": "INSERT", "payload": {"fake": "message"}})
    row = ben.ask("POST", "/rest/v1/projects", {"tenant_id": acme["id"], "name": "Live row"}).json()[0]["id"]
    ben.ask("PATCH", f"/rest/v1/projects?id=eq.{row}", {"name": "Live row 2"})
    ben.ask("DELETE", f"/rest/v1/projects?id=eq.{row}")
    await asyncio.sleep(4)
    kinds = [k for k in ("INSERT", "UPDATE", "DELETE") if any(k in m and row in m for m in owner.seen)]
    check("Live: the owner gets the new, changed and deleted row", kinds == ["INSERT", "UPDATE", "DELETE"], owner.seen)
    stolen = [m for who in (thief, public, changes, visitor) for m in who.seen if row in m or acme["id"] in m]
    check("Live: nobody else gets any of it", not stolen, stolen)
    for who in (owner, thief, public, changes, visitor):
        await who.close()


async def removed_member(ben: Person, acme: dict, admin: Person) -> None:
    """Dan leaves Acme while signed in and listening. His login token here lasts only seconds, to see that it ends."""
    dan = Person("dan@example.com").sign_up()
    add = {"tenant_id": acme["id"], "user_id": dan.id, "role": "member"}
    admin.ask("POST", "/rest/v1/memberships", add).raise_for_status()
    check("Members: a new member gets access", len(dan.rows("projects")) == 1)
    check("Members: can't make themselves admin", nothing_done(dan.ask("PATCH", f"/rest/v1/memberships?user_id=eq.{dan.id}", {"role": "admin"}))
          and nothing_done(dan.ask("DELETE", f"/rest/v1/memberships?user_id=eq.{ben.id}")))
    seconds = 25
    short = Person(token=setup.sign({"sub": dan.id, "role": "authenticated", "aud": "authenticated", "exp": int(time.time()) + seconds},
                                    settings()["JWT_SECRET"]))
    ears = Listener(short)
    check("Members: a member can listen", await ears.join(f"tenant:{acme['id']}"), ears.reply)
    admin.ask("DELETE", f"/rest/v1/memberships?user_id=eq.{dan.id}")
    check("Members: a removed member loses rows and files at once", not dan.rows("projects")
          and refused(dan.ask("GET", f"/storage/v1/object/authenticated/tenant-files/{acme['file']}")))
    check("Members: a removed member can't start listening again", not await Listener(dan).join(f"tenant:{acme['id']}"))
    rename = lambda name: ben.ask("PATCH", f"/rest/v1/tasks?id=eq.{acme['task']}", {"title": name})  # noqa: E731
    rename("While connected")
    await asyncio.sleep(3)
    late = any("While connected" in m for m in ears.seen)
    print(f"note   Members: a removed member who is still connected {'KEEPS getting' if late else 'no longer gets'} live updates")
    await asyncio.sleep(seconds)
    rename("After the token ended")
    await asyncio.sleep(3)
    check("Members: live updates end when their login token does", not any("After the token ended" in m for m in ears.seen))
    rename("Acme task")
    await ears.close()


def prove_the_test_works(carla: Person, acme: dict) -> None:
    """Break the rules on purpose. If this test and the check don't notice, their other answers mean nothing."""
    check("The rules check finds nothing wrong", compose("run", "--rm", "check", fail=False).returncode == 0)
    sql("alter table public.projects disable row level security")
    noticed, reported = leaks(carla, acme), compose("run", "--rm", "check", fail=False).stdout
    sql("alter table public.projects enable row level security")
    check("With the rule switched off, this test sees the leak", noticed == ["projects"], noticed)
    check("With the rule switched off, the rules check reports it", "without row-level security: projects" in reported, reported)
    check("With the rule back on, the leak is gone", not leaks(carla, acme))


def remove_trial_backup() -> None:
    def writable(function, path, _):  # restic makes its files read-only
        os.chmod(path, stat.S_IWRITE)
        function(path)
    if (HERE / TRIAL_DIR).exists():
        shutil.rmtree(HERE / TRIAL_DIR, onerror=writable)


def start() -> None:
    compose("up", "-d", "--wait")
    for _ in range(60):
        if web.get("/auth/v1/health").status_code == 200 and web.get("/storage/v1/status").status_code == 200:
            return
        time.sleep(1)
    sys.exit("The stack didn't start.")


def lose_everything_and_restore(people: dict[str, Person], acme: dict, birch: dict) -> None:
    env, aside = HERE / ".env", HERE / ".env.before-trial"
    password = settings()["RESTIC_PASSWORD"]
    began = time.time()
    compose("run", "--rm", "backup")
    print(f"note   Backup took {time.time() - began:.0f} s")
    people["ben"].ask("POST", "/rest/v1/projects", {"tenant_id": acme["id"], "name": "After the backup"})
    check("Backup: a restore refuses to overwrite data", compose("run", "--rm", "restore", fail=False).returncode != 0
          and len(people["ben"].rows("projects")) == 2)
    compose("--profile", "*", "down", "-v")
    left = subprocess.run(["docker", "volume", "ls", "-q", "--filter", "label=com.docker.compose.project=self-hosted-saas-foundation"],
                          capture_output=True, text=True).stdout.strip()
    check("Disaster: all storage is gone", left == "", left)
    env.replace(aside)
    began = time.time()
    read = ["docker", "run", "--rm", "-e", "RESTIC_PASSWORD", "-v", f"{(HERE / TRIAL_DIR).as_posix()}:/backup:ro", "restic/restic:0.20.0",
            "-r", "/backup", "--no-lock", "dump", "latest", "/source/settings/env"]
    wrong = subprocess.run(read, capture_output=True, env=os.environ | {"RESTIC_PASSWORD": "wrong"})
    check("Backup: unreadable without its password", wrong.returncode != 0 and not wrong.stdout)
    env.write_bytes(subprocess.run(read, capture_output=True, env=os.environ | {"RESTIC_PASSWORD": password}, check=True).stdout)
    check("Restore: settings are back", env.read_bytes() == aside.read_bytes())
    compose("run", "--rm", "restore")
    start()
    print(f"note   Restore took {time.time() - began:.0f} s")
    aside.unlink()
    old_token = people["carla"].token
    for person in people.values():
        person.sign_in()
    check("Restore: old logins still work", Person(token=old_token).ask("GET", "/rest/v1/projects").status_code == 200)
    check("Restore: Acme has its rows and file, without what came after the backup", intact(people["ben"], acme), people["ben"].rows("projects"))
    check("Restore: Birch has its rows and file", intact(people["carla"], birch))


def main() -> None:
    if not (HERE / ".env").exists():
        (HERE / ".env").write_text(setup.new_settings(), encoding="utf-8", newline="\n")
    start()
    if sql("select to_regclass('public.tenants') is not null") == "t":
        sys.exit("This stack is already in use. The trial deletes everything, so it only runs on a new install.")
    remove_trial_backup()
    compose("run", "--rm", "schema")
    compose("restart", "realtime")
    start()
    people = {name: Person(f"{name}@example.com").sign_up() for name in ("anna", "ben", "carla")}
    anna, ben, carla = people.values()
    acme, birch = tenant_with_data(anna, "Acme"), tenant_with_data(carla, "Birch")
    anna.ask("POST", "/rest/v1/memberships", {"tenant_id": acme["id"], "user_id": ben.id, "role": "member"}).raise_for_status()
    check("Setup: each tenant's own people see their data", intact(anna, acme) and intact(ben, acme) and intact(carla, birch))

    def attack() -> None:
        attack_api(carla, birch, ben, acme)
        attack_identity(carla, acme)
        own_files(carla, birch)
        attack_files(carla, birch, ben, acme)
        asyncio.run(attack_live(carla, birch, ben, acme))
        check("After all attacks, both tenants' data is unchanged", intact(ben, acme) and intact(carla, birch))

    attack()
    asyncio.run(removed_member(ben, acme, anna))
    prove_the_test_works(carla, acme)
    lose_everything_and_restore(people, acme, birch)
    print("Attacking again after the restore")
    attack()
    check("Rules check after the restore", compose("run", "--rm", "check", fail=False).returncode == 0)
    remove_trial_backup()
    print(f"\n{len(failures)} failed" if failures else "\nEverything passed")
    sys.exit(bool(failures))


if __name__ == "__main__":
    main()
