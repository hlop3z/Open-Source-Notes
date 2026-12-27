# /// script
# requires-python = ">=3.11"
# ///
"""Send made-up customer emails through LibreDesk and check what happens.

Usage: uv run try.py
Needs a new install started with docker-compose.test.yml. Takes about two
minutes, because it waits for a real reply target to be missed.
"""

import email
import imaplib
import json
import re
import smtplib
import sys
import time
import urllib.error
import urllib.request
from email.message import EmailMessage
from email.utils import make_msgid
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = "http://localhost:8220"
SUPPORT, CUSTOMER = "support@example.com", "customer@example.com"
headers = {"Content-Type": "application/json"}


def call(method, path, body=None, key=None):
    data = json.dumps(body).encode() if body is not None else None
    h = headers | ({"Authorization": key} if key else {})
    req = urllib.request.Request(SITE + path, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            if path.endswith("/login"):
                jar = "; ".join(c.split(";")[0] for c in r.headers.get_all("Set-Cookie", []))
                headers["Cookie"] = jar
                headers["X-CSRFTOKEN"] = re.search(r"csrf_token=([^;]+)", jar).group(1)
            raw = r.read().decode()
    except urllib.error.HTTPError as e:
        sys.exit(f"FAILED {method} {path}: {e.code} {e.read().decode()[:500]}")
    return json.loads(raw)["data"] if path.startswith("/api/") else raw


def status(path):
    try:
        with urllib.request.urlopen(SITE + path, timeout=30) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, ""


def check(label, ok, detail=""):
    print(f"{'ok    ' if ok else 'FAILED'} {label} {detail}")
    if not ok:
        sys.exit(1)


def wait(what, get, seconds=45):
    end = time.time() + seconds
    while time.time() < end:
        found = get()
        if found:
            return found
        time.sleep(1)
    sys.exit(f"FAILED: no {what} after {seconds} seconds")


def send(subject, text, reply_to=None):
    m = EmailMessage()
    m["From"], m["To"], m["Subject"], m["Message-ID"] = CUSTOMER, SUPPORT, subject, make_msgid(domain="example.com")
    if reply_to:
        m["In-Reply-To"] = m["References"] = reply_to
    m.set_content(text)
    with smtplib.SMTP("localhost", 8221, timeout=20) as s:
        s.send_message(m)


def customer_mail():
    box = imaplib.IMAP4("localhost", 8222, timeout=20)
    try:
        box.login(CUSTOMER, "any")
        box.select("INBOX")
        ids = box.search(None, "ALL")[1][0].split()
        return [email.message_from_bytes(box.fetch(i, "(RFC822)")[1][0][1]) for i in ids]
    finally:
        box.logout()


def conversations():
    page = call("GET", "/api/v1/conversations/all?page=1&page_size=50")
    return {c["subject"]: c for c in page["results"] or []}


env = dict(line.split("=", 1) for line in (HERE / ".env").read_text(encoding="utf-8").splitlines()
           if "=" in line and not line.startswith("#"))
call("POST", "/api/v1/auth/login", {"email": "System", "password": env["SYSTEM_PASSWORD"].strip()})
if call("GET", "/api/v1/inboxes"):
    sys.exit("Stopped: this LibreDesk already has an inbox. Use a new install for the sample.")

# --- Set up: owner, hours, reply targets, teams, routing, mailbox ---
owner = call("POST", "/api/v1/agents", {
    "first_name": "Sample", "last_name": "Owner", "email": "owner@example.com",
    "roles": ["Admin"], "teams": [], "enabled": True})["id"]
key = call("POST", f"/api/v1/agents/{owner}/api-key")
owner_key = f"token {key['api_key']}:{key['api_secret']}"

hours = call("POST", "/api/v1/business-hours", {
    "name": "Always open", "description": "", "is_always_open": True, "hours": {}, "holidays": []})["id"]


def target(name, recipients):
    alerts = [{"type": "warning", "metric": "first_response", "recipients": recipients,
               "time_delay_type": "before", "time_delay": "1m"},
              {"type": "breach", "metric": "first_response", "recipients": recipients,
               "time_delay_type": "immediately", "time_delay": ""}]
    return call("POST", "/api/v1/sla", {"name": name, "description": "", "first_response_time": "1m10s",
                                        "resolution_time": "24h", "next_response_time": None,
                                        "notifications": alerts})["id"]


def team(name, sla):
    return call("POST", "/api/v1/teams", {
        "name": name, "emoji": "", "timezone": "UTC", "conversation_assignment_type": "Manual",
        "business_hours_id": hours, "sla_policy_id": sla, "max_auto_assigned_conversations": 0})["id"]


support = team("Support", target("Assigned person only", ["assigned_user"]))
escalations = team("Escalations", target("Assigned person and owner", ["assigned_user", str(owner)]))


def rule(name, operator, value, to_team, weight):
    where = [{"field": f, "field_type": "conversation", "operator": operator, "value": value,
              "case_sensitive_match": False} for f in ("subject", "content")]
    call("POST", "/api/v1/automations/rules", {
        "name": name, "description": "", "type": "new_conversation", "events": [], "enabled": True,
        "weight": weight, "execution_mode": "first_match",
        "rules": [{"group_operator": "OR",
                   "groups": [{"logical_op": "OR", "rules": where}, {"logical_op": "OR", "rules": []}],
                   "actions": [{"type": "assign_team", "value": [str(to_team)]}]}]})


rule("Escalate", "contains", "refund, complaint, security", escalations, 1)
rule("Everything else", "set", "", support, 2)
call("PUT", "/api/v1/automations/rules/execution-mode", {"mode": "first_match"})

login = {"username": SUPPORT, "password": "any", "tls_type": "none", "tls_skip_verify": False}
call("POST", "/api/v1/inboxes", {
    "name": "Support", "channel": "email", "enabled": True, "from": f"Support <{SUPPORT}>",
    "config": {"auth_type": "password", "from": f"Support <{SUPPORT}>",
               "smtp": [login | {"host": "mail", "port": 3025, "auth_protocol": "none", "max_conns": 2,
                                 "max_msg_retries": 1, "idle_timeout": "15s", "pool_wait_timeout": "15s",
                                 "hello_hostname": ""}],
               "imap": [login | {"host": "mail", "port": 3143, "mailbox": "INBOX", "read_interval": "5s",
                                 "scan_inbox_since": "48h"}]}})
check("owner, teams, rules, targets and mailbox", True)

# --- Help center: published answers are public, drafts are not ---
center = call("POST", "/api/v1/help-centers", {
    "name": "Help", "slug": "help", "page_title": "Help", "default_locale": "en",
    "allowed_locales": ["en"], "theme": {}})["id"]
topic = call("POST", f"/api/v1/help-centers/{center}/collections", {
    "name": "Accounts", "locale": "en", "is_published": True})["id"]
for title, state in (("Reset your password", "published"), ("Unfinished answer", "draft")):
    call("POST", f"/api/v1/collections/{topic}/articles", {
        "title": title, "locale": "en", "status": state, "content": "<p>Choose Forgot password.</p>"})
code, page = status("/hc/help/en/articles/reset-your-password")
check("published answer is public", code == 200 and "Forgot password" in page, "/hc/help/en")
check("draft answer is hidden", status("/hc/help/en/articles/unfinished-answer")[0] == 404)

# --- Three emails: routine, escalated, and one that is never claimed ---
send("How do I reset my password?", "I can't sign in.")
send("I want my money back", "Please send me a REFUND.")
send("Where is my order?", "It has not arrived.")
started = time.time()
found = wait("conversations", lambda: len(c := conversations()) == 3 and c)
wait("routing", lambda: all(c["assigned_team_id"] for c in conversations().values()))
found = conversations()
routine, urgent, unclaimed = (found[s] for s in (
    "How do I reset my password?", "I want my money back", "Where is my order?"))
check("routine email goes to Support", routine["assigned_team_id"] == support)
check("refund goes to Escalations", urgent["assigned_team_id"] == escalations)

# --- Answer the routine one, then let the customer write back ---
call("PUT", f"/api/v1/conversations/{routine['uuid']}/assignee/user", {"assignee_id": owner})
call("POST", f"/api/v1/conversations/{routine['uuid']}/messages", {
    "message": f'<p>Choose Forgot password. More: {SITE}/hc/help/en/articles/reset-your-password</p>',
    "sender_type": "agent", "to": [CUSTOMER], "cc": [], "bcc": [], "attachments": [], "private": False},
    key=owner_key)
answer = wait("reply in the customer's mailbox", customer_mail)[0]
check("customer receives the reply", True, answer["Subject"])
send(answer["Subject"], "Thank you, that worked.", reply_to=answer["Message-ID"])


def thread():
    page = call("GET", f"/api/v1/conversations/{routine['uuid']}/messages?page=1&page_size=50")
    return [m for m in page["results"] if m["type"] == "incoming"]


wait("customer's follow-up", lambda: len(thread()) == 2)
check("follow-up stays in the same conversation", len(conversations()) == 3)


# --- Reply targets: nobody answers the other two ---
def alerts(conversation, kind):
    page = call("GET", "/api/v1/notifications?limit=100", key=owner_key)
    items = page if isinstance(page, list) else page.get("results") or page.get("notifications") or []
    number = str(conversation["reference_number"])
    return [n for n in items if number in json.dumps(n) and kind in n["notification_type"]]


wait("warning before the target", lambda: alerts(urgent, "warning"), 60)
check("owner is warned before the target is missed", True, f"after {time.time() - started:.0f}s")
wait("alert after the target", lambda: alerts(urgent, "breach"), 120)
check("owner is alerted once it is missed", True, f"after {time.time() - started:.0f}s")
check("answered request causes no alert", not alerts(routine, "sla"))
time.sleep(25)  # one more round of alerts, so a late one isn't mistaken for none
check("unclaimed request, alert only to the assigned person: nobody is told", not alerts(unclaimed, "sla"))
