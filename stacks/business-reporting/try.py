# /// script
# requires-python = ">=3.11"
# ///
"""Build a sample dashboard from the quote-to-cash stack and check its numbers.

Usage: uv run try.py
Needs both stacks running, sample data from ../quote-to-cash/try.py, and a
Metabase that has not been set up yet. It uses the newest organization.
"""

import json
import re
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "http://localhost:8210/api"
headers = {"Content-Type": "application/json"}


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"FAILED {method} {path}: {e.code} {e.read().decode()[:600]}")
    return json.loads(raw) if raw else {}


def check(label, ok, detail=""):
    print(f"{'ok    ' if ok else 'FAILED'} {label} {detail}")
    if not ok:
        sys.exit(1)


def mariadb(sql, login='-uroot -p"$MARIADB_ROOT_PASSWORD"'):
    return subprocess.run(
        ["docker", "compose", "-f", str(HERE.parent / "quote-to-cash" / "docker-compose.yml"),
         "exec", "-T", "bigcapital-db", "sh", "-c", f"mariadb -N {login}"],
        input=sql, capture_output=True, text=True, encoding="utf-8")


env = dict(line.split("=", 1) for line in (HERE / ".env").read_text(encoding="utf-8").splitlines()
           if "=" in line and not line.startswith("#"))
password = env["REPORTING_PASSWORD"].strip()

found = mariadb("SELECT table_schema FROM information_schema.tables WHERE table_name = 'SALES_INVOICES' "
                "ORDER BY create_time DESC LIMIT 1;")
tenant = found.stdout.strip()
if not re.fullmatch(r"[A-Za-z0-9_]+", tenant):
    sys.exit(f"FAILED: no Bigcapital organization found. {found.stderr.strip()}")
sql = (HERE / "quote-to-cash.sql").read_text(encoding="utf-8")
made = mariadb(sql.replace("TENANT_DB", tenant).replace("PASSWORD", password))
check("read-only view and user", made.returncode == 0, made.stderr.strip())

login = f"-ureporting -p{password}"
check("reader sees the view", mariadb("SELECT COUNT(*) FROM reporting.invoices;", login).returncode == 0)
check("reader can't see other tables", mariadb(f"SELECT * FROM {tenant}.USERS;", login).returncode != 0)
check("reader can't write", mariadb("CREATE TABLE reporting.x (id INT);", login).returncode != 0)

props = call("GET", "/session/properties")
if props.get("has-user-setup"):
    sys.exit("Stopped: this Metabase already has an account. Use a new install for the sample.")
admin = {"email": "sample@example.com", "password": "Sample-" + secrets.token_hex(8)}
session = call("POST", "/setup", {
    "token": props["setup-token"],
    "user": admin | {"first_name": "Sample", "last_name": "Owner", "site_name": "Sample Studio"},
    "prefs": {"site_name": "Sample Studio", "site_locale": "en", "allow_tracking": False}})
headers["X-Metabase-Session"] = session["id"]
print(f"       sign in at http://localhost:8210 as {admin['email']} / {admin['password']}")

db = call("POST", "/database", {
    "name": "Invoices", "engine": "mysql",
    "details": {"host": "bigcapital-db", "port": 3306, "dbname": "reporting",
                "user": "reporting", "password": password, "ssl": False}})["id"]
check("Metabase connected", True)


def card(name, query, display="scalar"):
    return call("POST", "/card", {
        "name": name, "display": display, "visualization_settings": {},
        "dataset_query": {"type": "native", "database": db, "native": {"query": query}}})["id"]


def rows(card_id):
    out = call("POST", f"/card/{card_id}/query")
    if out.get("status") != "completed":
        sys.exit(f"FAILED: query {card_id}: {out.get('error')}")
    return out["data"]["rows"]


expected = {"Invoiced": 2400, "Paid": 1500, "Due": 900, "Overdue": 900}
cards = {n: card(n, f"SELECT SUM({n.lower()}) AS {n.lower()} FROM invoices") for n in expected}
for name, want in expected.items():
    got = float(rows(cards[name])[0][0])
    check(name, got == want, f"{got:.2f}")
late = card("Who to chase", "SELECT customer, invoice_no, due_date, overdue FROM invoices "
            "WHERE overdue > 0 ORDER BY due_date", "table")
check("Who to chase", len(rows(late)) == 1, str(rows(late)[0][:2]))

board = call("POST", "/dashboard", {"name": "Money owed"})["id"]
layout = [{"id": -i - 1, "card_id": c, "row": 0, "col": i * 6, "size_x": 6, "size_y": 3}
          for i, c in enumerate(cards.values())]
layout.append({"id": -9, "card_id": late, "row": 3, "col": 0, "size_x": 24, "size_y": 5})
saved = call("PUT", f"/dashboard/{board}", {"dashcards": layout})
check("dashboard", len(saved["dashcards"]) == 5, f"http://localhost:8210/dashboard/{board}")
