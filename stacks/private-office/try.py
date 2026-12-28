# /// script
# requires-python = ">=3.11"
# dependencies = ["cryptography>=43"]
# ///
"""Try the stack with made-up data, then lose everything and restore it.

It saves a password with an attached file and a document with an attached file,
backs up, deletes all storage and the settings file, and rebuilds from nothing but
the backup folder and its password. It DELETES this stack's data, so it only runs on
a new install. It uses its own backup folder, `backup-trial`.

Usage: uv run try.py
"""

import base64
import hashlib
import hmac
import json
import os
import secrets
import shutil
import socket
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

from cryptography.hazmat.primitives import hashes, padding, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.hkdf import HKDFExpand

HERE = Path(__file__).resolve().parent
VAULT, DOCS = "https://localhost:8240", "http://localhost:8241"
TRIAL_DIR = "./backup-trial"  # used instead of BACKUP_DIR, so a real backup is never touched
RESTIC = "restic/restic:0.20.0"
EMAIL = "sample@example.com"
failures = []

# The stack's own certificate isn't trusted here, and this only talks to this computer.
urllib.request.install_opener(urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl._create_unverified_context())))
# Windows tries IPv6 first for localhost and loses 2 seconds a request.
_lookup = socket.getaddrinfo
socket.getaddrinfo = lambda host, port, family=0, *a, **kw: _lookup(host, port, socket.AF_INET, *a, **kw)


def check(name, ok, detail=""):
    print(f"{'ok    ' if ok else 'FAILED'} {name} {detail}".rstrip(), flush=True)
    if not ok:
        failures.append(name)


def compose(*args, fail=True):
    r = subprocess.run(["docker", "compose", *args], cwd=HERE, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env=os.environ | {"BACKUP_DIR": TRIAL_DIR})
    if fail and r.returncode:
        sys.exit(f"FAILED docker compose {' '.join(args)}:\n{(r.stdout + r.stderr)[-1500:]}")
    return r


def remove_trial_backup():
    folder = HERE / TRIAL_DIR
    for f in folder.rglob("*"):
        f.chmod(0o700)  # restic's files are read-only, which stops Windows deleting them
    if folder.exists():
        shutil.rmtree(folder)


def http(method, url, body=None, headers=None, raw=False):
    if isinstance(body, dict):
        body, headers = json.dumps(body).encode(), {"Content-Type": "application/json"} | (headers or {})
    try:
        with urllib.request.urlopen(
            urllib.request.Request(url, data=body, headers=headers or {}, method=method), timeout=60
        ) as r:
            data = r.read()
            if raw:
                return data, r.headers
            return json.loads(data) if data.strip() else {}
    except urllib.error.HTTPError as e:
        sys.exit(f"FAILED {method} {url}: {e.code} {e.read()[:500]}")


def multipart(fields, name, data):
    b = uuid.uuid4().hex
    out = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items())
    out += (f'--{b}\r\nContent-Disposition: form-data; name="{"data" if name == "blob" else "file"}"; filename="{name}"\r\n'
            "Content-Type: application/octet-stream\r\n\r\n").encode() + data + f"\r\n--{b}--\r\n".encode()
    return out, {"Content-Type": f"multipart/form-data; boundary={b}"}


def wait_ready():
    for url in (VAULT + "/alive", DOCS + "/api/health"):
        for _ in range(90):
            try:
                urllib.request.urlopen(url, timeout=3)
                break
            except OSError:
                time.sleep(1)
        else:
            sys.exit(f"FAILED {url} didn't start")


# --- Vaultwarden: entries are encrypted before they leave the client, as in Bitwarden's apps ---
b64 = lambda data: base64.b64encode(data).decode()


def seal(data, key):
    """Encrypt with a 64-byte key: (iv, ciphertext, mac)."""
    iv, pad = os.urandom(16), padding.PKCS7(128).padder()
    enc = Cipher(algorithms.AES(key[:32]), modes.CBC(iv)).encryptor()
    ct = enc.update(pad.update(data) + pad.finalize()) + enc.finalize()
    return iv, ct, hmac.new(key[32:], iv + ct, hashlib.sha256).digest()


def unseal(iv, ct, mac, key):
    if not hmac.compare_digest(mac, hmac.new(key[32:], iv + ct, hashlib.sha256).digest()):
        raise ValueError("wrong key or damaged data")
    dec, pad = Cipher(algorithms.AES(key[:32]), modes.CBC(iv)).decryptor(), padding.PKCS7(128).unpadder()
    return pad.update(dec.update(ct) + dec.finalize()) + pad.finalize()


def lock(data, key):
    return "2." + "|".join(b64(part) for part in seal(data if isinstance(data, bytes) else data.encode(), key))


def unlock(text, key):
    return unseal(*(base64.b64decode(part) for part in text.split(".", 1)[1].split("|")), key)


def master(password):
    """The key that opens the vault, and the hash that proves the password to the server."""
    key = hashlib.pbkdf2_hmac("sha256", password.encode(), EMAIL.encode(), 600_000)
    login = b64(hashlib.pbkdf2_hmac("sha256", key, password.encode(), 1))
    return b"".join(HKDFExpand(hashes.SHA256(), 32, info).derive(key) for info in (b"enc", b"mac")), login


def vault_sign_up(password):
    stretched, login = master(password)
    user_key = os.urandom(64)
    pair = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private = pair.private_bytes(serialization.Encoding.DER, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    public = pair.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    token = http("POST", VAULT + "/identity/accounts/register/send-verification-email",
                 {"email": EMAIL, "name": "Sample"}, {"Accept": "application/json"})
    kdf = {"kdfType": 0, "iterations": 600_000}
    http("POST", VAULT + "/identity/accounts/register/finish", {
        "email": EMAIL, "emailVerificationToken": token,
        "userAsymmetricKeys": {"publicKey": b64(public), "encryptedPrivateKey": lock(private, user_key)},
        "masterPasswordAuthentication": {"kdf": kdf, "salt": EMAIL, "masterPasswordAuthenticationHash": login},
        "masterPasswordUnlock": {"kdf": kdf, "salt": EMAIL, "masterKeyWrappedUserKey": lock(user_key, stretched)},
    })


def vault_sign_in(password):
    stretched, login = master(password)
    form = urllib.parse.urlencode({
        "grant_type": "password", "username": EMAIL, "password": login, "scope": "api offline_access",
        "client_id": "web", "device_identifier": str(uuid.uuid4()), "device_name": "trial", "device_type": "9"}).encode()
    r = http("POST", VAULT + "/identity/connect/token", form,
             {"Content-Type": "application/x-www-form-urlencoded", "Bitwarden-Client-Version": "2026.12.0", "Device-Type": "9"})
    return {"Authorization": "Bearer " + r["access_token"]}, unlock(r.get("Key") or r["key"], stretched)


def vault_save(auth, key, name, password, file):
    entry = http("POST", VAULT + "/api/ciphers", {
        "type": 1, "name": lock(name, key),
        "login": {"username": lock("office", key), "password": lock(password, key)}}, auth)
    file_key = os.urandom(64)
    iv, ct, mac = seal(file, file_key)
    blob = b"\x02" + iv + mac + ct
    up = http("POST", f"{VAULT}/api/ciphers/{entry['id']}/attachment/v2",
              {"key": lock(file_key, key), "fileName": lock("recovery.txt", key), "fileSize": len(blob)}, auth)
    body, headers = multipart({}, "blob", blob)
    http("POST", f"{VAULT}/api/ciphers/{entry['id']}/attachment/{up['attachmentId']}", body, auth | headers)


def vault_read(auth, key):
    """{name: (password, attached file)}, decrypted."""
    out = {}
    for c in http("GET", VAULT + "/api/sync?excludeDomains=true", headers=auth)["ciphers"]:
        a = c["attachments"][0]
        url = urllib.parse.urlsplit(http("GET", f"{VAULT}/api/ciphers/{c['id']}/attachment/{a['id']}", headers=auth)["url"])
        blob, _ = http("GET", f"{VAULT}{url.path}?{url.query}", raw=True)
        file = unseal(blob[1:17], blob[49:], blob[17:49], unlock(a["key"], key))
        out[unlock(c["name"], key).decode()] = (unlock(c["login"]["password"], key).decode(), file)
    return out


# --- Docmost ---
def docs_sign_in(password, setup=False):
    body = {"email": EMAIL, "password": password}
    if setup:
        body |= {"name": "Sample", "workspaceName": "Sample Office"}
    _, headers = http("POST", f"{DOCS}/api/auth/{'setup' if setup else 'login'}", json.dumps(body).encode(),
                      {"Content-Type": "application/json"}, raw=True)
    cookies = [c.split(";")[0] for c in headers.get_all("Set-Cookie") or []]  # there can be more than one
    session = [c for c in cookies if c.startswith("authToken=")]
    if not session:
        sys.exit(f"FAILED Docmost sign-in gave no session, only: {[c.split('=')[0] for c in cookies]}")
    return {"Cookie": session[0]}


def docs(path, body, auth):
    r = http("POST", DOCS + "/api" + path, body, auth)
    return r.get("data", r)


def docs_save(auth, title, text, file=None):
    space = docs("/spaces", {}, auth)["items"][0]["id"]
    page = docs("/pages/create", {"title": title, "spaceId": space, "content": text, "format": "markdown"}, auth)
    if file is None:
        return page["id"], None
    body, headers = multipart({"pageId": page["id"], "type": "file"}, "plan.txt", file)
    up = http("POST", DOCS + "/api/files/upload", body, auth | headers)
    up = up.get("data", up)
    return page["id"], f"{DOCS}/api/files/{up['id']}/plan.txt"


def docs_titles(auth):
    space = docs("/spaces", {}, auth)["items"][0]["id"]
    return {p["title"] for p in docs("/pages/sidebar-pages", {"spaceId": space}, auth)["items"]}


def main():
    env, aside = HERE / ".env", HERE / ".env.before-trial"
    if not env.exists() or aside.exists():
        sys.exit("Needs a .env file, and no .env.before-trial left from an earlier trial.")
    wait_ready()
    if compose("exec", "-T", "docmost-db", "psql", "-U", "docmost", "-tAc", "select count(*) from users").stdout.strip() != "0":
        sys.exit("This install already has users. The trial deletes all data, so it only runs on a new install.")
    remove_trial_backup()
    restic_password = next(l.split("=", 1)[1].strip() for l in env.read_text("utf-8").splitlines() if l.startswith("RESTIC_PASSWORD="))
    password, wifi = "Sample-" + secrets.token_hex(8), "wifi-" + secrets.token_hex(8)
    code, plan = secrets.token_hex(200).encode(), secrets.token_hex(50_000).encode()

    vault_sign_up(password)
    auth, key = vault_sign_in(password)
    vault_save(auth, key, "Office wifi", wifi, code)
    check("password and file saved", vault_read(auth, key) == {"Office wifi": (wifi, code)})
    d = docs_sign_in(password, setup=True)
    page, file_url = docs_save(d, "Evacuation plan", "Meet at the **north gate**.", plan)
    check("page and file saved", http("GET", file_url, headers=d, raw=True)[0] == plan)

    print("\nBack up")
    started = time.time()
    compose("run", "--rm", "backup")
    check("first backup", True, f"{time.time() - started:.0f}s")
    docs_save(d, "Second page", "Added after the first backup.")
    compose("run", "--rm", "backup")
    docs_save(d, "Too late", "Added after the last backup.")
    files = [f for f in (HERE / TRIAL_DIR).rglob("*") if f.is_file()]
    readable = [f.name for f in files if any(s in f.read_bytes() for s in (EMAIL.encode(), b"north gate", plan[:40], password.encode()))]
    check("backup is unreadable without its password", files and not readable, f"{len(files)} files")
    r = compose("run", "--rm", "restore", fail=False)
    check("restore refuses to overwrite existing data", r.returncode != 0 and "Too late" in docs_titles(d))

    print("\nLose everything")
    compose("--profile", "*", "down", "-v")
    env.rename(aside)
    left = subprocess.run(["docker", "volume", "ls", "-q", "--filter", "label=com.docker.compose.project=private-office"],
                          capture_output=True, text=True).stdout.split()
    check("all storage and settings are gone", not left and not env.exists(), str(left or ""))

    print("\nRestore from the backup folder and its password")
    started = time.time()
    try:
        r = subprocess.run(["docker", "run", "--rm", "-e", "RESTIC_PASSWORD", "-v", f"{(HERE / TRIAL_DIR).as_posix()}:/backup:ro",
                            RESTIC, "-r", "/backup", "--no-lock", "dump", "latest", "/source/settings/env"],
                           capture_output=True, env=os.environ | {"RESTIC_PASSWORD": restic_password})
        check("settings recovered", r.stdout == aside.read_bytes(), r.stderr.decode()[-200:] if r.returncode else "")
        env.write_bytes(r.stdout)
        compose("run", "--rm", "restore")
        compose("up", "-d")
        wait_ready()
    finally:
        if not env.exists() or not env.stat().st_size:
            aside.replace(env)
    print(f"       took {time.time() - started:.0f}s")
    auth, key = vault_sign_in(password)
    check("password and its file are back", vault_read(auth, key) == {"Office wifi": (wifi, code)})
    d = docs_sign_in(password)
    text = json.dumps(docs("/pages/info", {"pageId": page, "includeContent": True, "format": "markdown"}, d))
    check("page is back", "north gate" in text)
    check("its file is back", http("GET", file_url, headers=d, raw=True)[0] == plan)
    titles = docs_titles(d)
    check("page from the second backup is back", "Second page" in titles)
    check("page added after the last backup is lost, as expected", "Too late" not in titles)
    vault_save(auth, key, "New entry", "after", b"new")
    docs_save(d, "Written after the restore", "ok")
    check("both apps accept new data", len(vault_read(auth, key)) == 2 and "Written after the restore" in docs_titles(d))

    if not failures:
        aside.unlink(missing_ok=True)
        remove_trial_backup()
    print("\n" + (f"FAILED: {len(failures)} checks" if failures else "All checks passed"))
    print(f"Sample sign-in: {EMAIL} / {password}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
