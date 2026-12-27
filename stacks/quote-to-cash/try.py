# /// script
# requires-python = ">=3.11"
# ///
"""Run made-up data through Bigcapital: quote, invoice, PDF, payment.

Usage: uv run try.py
It registers a new sample organization each time, so use it on a test install.
"""

import json
import sys
import time
import urllib.error
import urllib.request
from datetime import date, timedelta

BASE = "http://localhost:8200/api"
headers = {"Content-Type": "application/json", "Accept": "application/json"}


def call(method, path, body=None, accept=None):
    data = json.dumps(body).encode() if body is not None else None
    h = headers | ({"Accept": accept} if accept else {})
    req = urllib.request.Request(BASE + path, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"FAILED {method} {path}: {e.code} {e.read().decode()[:600]}")
    if accept:
        return raw
    return json.loads(raw) if raw else {}


def pick(obj, *names):
    """First of several spellings: responses mix snake_case and camelCase."""
    for n in names:
        if n in obj:
            return obj[n]
    sys.exit(f"FAILED: none of {names} in {json.dumps(obj)[:600]}")


def check(label, ok, detail=""):
    print(f"{'ok    ' if ok else 'FAILED'} {label} {detail}")
    if not ok:
        sys.exit(1)


stamp = int(time.time())
today = date.today()
user = {"email": f"sample{stamp}@example.com", "password": f"sample-{stamp}"}

call("POST", "/auth/signup", user | {"firstName": "Sample", "lastName": "Owner"})
session = call("POST", "/auth/signin", user)
headers["Authorization"] = "Bearer " + pick(session, "access_token", "accessToken")
headers["organization-id"] = pick(session, "organization_id", "organizationId")

call("POST", "/organization/build", {
    "name": "Sample Studio", "location": "US", "baseCurrency": "USD",
    "timezone": "America/New_York", "fiscalYear": "january", "language": "en"})
for _ in range(45):
    org = call("GET", "/organization/current")
    if pick(org, "is_ready", "isReady"):
        break
    time.sleep(1)
else:
    sys.exit("FAILED: the organization was not ready after 45 seconds")
check("organization created", True)

accounts = call("GET", "/accounts")
accounts = accounts if isinstance(accounts, list) else pick(accounts, "accounts", "data")


def account(kind):
    for a in accounts:
        if pick(a, "account_type", "accountType") == kind:
            return a["id"]
    sys.exit(f"FAILED: no '{kind}' account")


customer = call("POST", "/customers", {
    "displayName": "Example Client", "customerType": "business", "currencyCode": "USD"})["id"]
item = call("POST", "/items", {
    "name": "Design work", "type": "service", "sellable": True, "purchasable": False,
    "sellAccountId": account("income"), "sellPrice": 500})["id"]
lines = [{"index": 1, "itemId": item, "quantity": 3, "rate": 500, "description": "Design work"}]

quote = call("POST", "/sale-estimates", {
    "customerId": customer, "estimateDate": str(today),
    "expirationDate": str(today + timedelta(days=30)),
    "estimateNumber": f"Q-{stamp}", "delivered": True, "entries": lines})
call("PUT", f"/sale-estimates/{quote['id']}/approve")
check("quote approved", True, f"Q-{stamp}")

# The agreement number goes in the reference, so an invoice can be traced back.
invoice = call("POST", "/sale-invoices", {
    "customerId": customer, "invoiceDate": str(today),
    "dueDate": str(today + timedelta(days=14)), "invoiceNo": f"INV-{stamp}",
    "referenceNo": f"AGR-{stamp}", "delivered": True, "entries": lines,
    "fromEstimateId": quote["id"]})["id"]
due = float(pick(call("GET", f"/sale-invoices/{invoice}"), "due_amount", "dueAmount"))
check("invoice total", due == 1500, f"{due:.2f}")

pdf = call("GET", f"/sale-invoices/{invoice}", accept="application/pdf")
check("invoice PDF", pdf[:4] == b"%PDF", f"{len(pdf)} bytes")

call("POST", "/payments-received", {
    "customerId": customer, "paymentDate": str(today), "exchangeRate": 1,
    "depositAccountId": account("bank"), "paymentReceiveNo": f"PAY-{stamp}",
    "entries": [{"index": 1, "invoiceId": invoice, "paymentAmount": 1500}]})
due = float(pick(call("GET", f"/sale-invoices/{invoice}"), "due_amount", "dueAmount"))
check("paid in full, still due", due == 0, f"{due:.2f}")

# Two more, so a report has something to get wrong: one overdue with a discount,
# and one draft that must not count as income yet.
late = call("POST", "/sale-invoices", {
    "customerId": customer, "invoiceDate": str(today - timedelta(days=45)),
    "dueDate": str(today - timedelta(days=15)), "invoiceNo": f"INV-{stamp}-LATE",
    "delivered": True, "discountType": "percentage", "discount": 10,
    "entries": [lines[0] | {"quantity": 2}]})["id"]
due = float(pick(call("GET", f"/sale-invoices/{late}"), "due_amount", "dueAmount"))
check("overdue invoice, 10% off 1000", due == 900, f"{due:.2f}")
call("POST", "/sale-invoices", {
    "customerId": customer, "invoiceDate": str(today),
    "dueDate": str(today + timedelta(days=14)), "invoiceNo": f"INV-{stamp}-DRAFT",
    "delivered": False, "entries": [lines[0] | {"quantity": 1}]})
check("draft invoice", True)

print(f"\nSign in at http://localhost:8200 as {user['email']} / {user['password']}")
