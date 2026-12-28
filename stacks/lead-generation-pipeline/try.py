# /// script
# requires-python = ">=3.11"
# ///
"""Try the whole pipeline on made-up company websites. Nothing real is visited and nobody is contacted.

Usage: uv run try.py            (needs a graphics card with about 16 GB; takes about 8 minutes)
       uv run try.py --keep     (leaves the trial CRM running on http://localhost:8271)
"""

import datetime
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "trial"))
sys.stdout.reconfigure(encoding="utf-8")  # company names and models use letters that Windows logs can't store
from sites import DOMAINS, NEVER  # noqa: E402

LEADS = HERE / "trial" / "leads"
PORT = "8271"
ENV = os.environ | {"CRM_PORT": PORT, "DB_PASSWORD": secrets.token_hex(24), "ENCRYPTION_KEY": secrets.token_hex(32), "CRM_KEY": "", "PYTHONUTF8": "1", "MSYS_NO_PATHCONV": "1"}
ENV.setdefault("MODEL", "gpt-oss:20b")
LOGIN = {"e": "trial@example.com", "p": "Sample-password-1"}
failed = []


def compose(*args: str, check: bool = True, **env: str) -> str:
    p = subprocess.run(["docker", "compose", "--project-directory", str(HERE), "-f", str(HERE / "docker-compose.yml"), "-f", str(HERE / "trial" / "docker-compose.yml"), *args],
                       capture_output=True, text=True, encoding="utf-8", env=ENV | env)
    if check and p.returncode:
        raise RuntimeError(f"{' '.join(args)}\n{p.stdout[-1500:]}\n{p.stderr[-1500:]}")
    return p.stdout + ("" if check else p.stderr)


def step(name: str, check: bool = True, **env: str) -> str:
    return compose("run", "--rm", "--no-deps", "-T", name, check=check, **env)


def check(name: str, ok: bool, detail: object = "") -> None:
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + (f"  ({detail})" if detail != "" else ""), flush=True)
    if not ok:
        failed.append(name)


def http(method: str, path: str, body=None, token: str = ""):
    url = f"http://127.0.0.1:{PORT}"
    r = urllib.request.Request(url + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                               headers={"Content-Type": "application/json", "Host": f"localhost:{PORT}", "Origin": f"http://localhost:{PORT}"} | ({"Authorization": f"Bearer {token}"} if token else {}))
    for _ in range(8):
        try:
            with urllib.request.urlopen(r, timeout=60) as x:
                return json.loads(x.read() or b"null")
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise RuntimeError(f"{method} {path}: {e.code} {e.read()[:400]}") from None
            time.sleep(10)
    raise RuntimeError("The CRM stayed too busy.")


def gql(query: str, variables: dict | None = None, token: str = "") -> dict:
    d = http("POST", "/metadata", {"query": query, "variables": variables or {}}, token)
    if d.get("errors"):
        raise RuntimeError(json.dumps(d["errors"])[:500])
    return d["data"]


def crm_key() -> str:
    """What a person does once in the browser: make an account, a workspace and an API key."""
    tokens = "tokens{accessOrWorkspaceAgnosticToken{token}}"
    def token(d): return d["tokens"]["accessOrWorkspaceAgnosticToken"]["token"]
    user = token(gql("mutation($e:String!,$p:String!){signUp(email:$e,password:$p){" + tokens + "}}", LOGIN)["signUp"])
    login = gql("mutation($i:SignUpInNewWorkspaceInput){signUpInNewWorkspace(input:$i){loginToken{token}}}", {"i": {"displayName": "Trial"}}, user)["signUpInNewWorkspace"]["loginToken"]["token"]
    user = token(gql("mutation($l:String!,$o:String!){getAuthTokensFromLoginToken(loginToken:$l,origin:$o){" + tokens + "}}", {"l": login, "o": f"http://localhost:{PORT}"})["getAuthTokensFromLoginToken"])
    gql("mutation{activateWorkspace(data:{}){id}}", None, user)
    role = next(r["id"] for r in gql("{getRoles{id label}}", None, user)["getRoles"] if r["label"] == "Admin")
    until = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=2)).isoformat()
    key = gql("mutation($i:CreateApiKeyInput!){createApiKey(input:$i){id}}", {"i": {"name": "leads", "expiresAt": until, "roleId": role}}, user)["createApiKey"]["id"]
    return gql("mutation($k:UUID!,$x:String!){generateApiKeyToken(apiKeyId:$k,expiresAt:$x){token}}", {"k": key, "x": until}, user)["generateApiKeyToken"]["token"]


def requests() -> list[dict]:
    lines = compose("logs", "--no-log-prefix", "sites").splitlines()
    return [json.loads(line) for line in lines if line.startswith("{")]


def file(name: str) -> dict:
    p = LEADS / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def write_settings(limit: int) -> None:
    text = (HERE / "example.toml").read_text(encoding="utf-8")
    text = text[: text.index("# Pages that list companies")]
    for key, value in (("max_companies", limit), ("seconds_between", 1), ("user_agent", '"TrialLeads/1.0 (+https://www.trial.example/crawler)"'), ("privacy_page", '"https://www.trial.example/privacy"')):
        text = re.sub(rf"^{key} = (\"[^\"]*\"|\d+)", f"{key} = {value}", text, flags=re.MULTILINE)
    for url, country in (("http://directory.example/gb", "GB"), ("http://directory.example/fr", "FR"), ("http://closeddirectory.example/gb", "GB")):
        text += f'\n[[sources]]\nurl = "{url}"\ncountry = "{country}"\n'
    (LEADS / "leads.toml").write_text(text, encoding="utf-8", newline="\n")


def crawling() -> None:
    print("\nReading the websites")
    write_settings(limit=3)
    refused = step("collect", TRIAL_PRIVATE="")
    check("links to private addresses are never followed", "private address" in refused and not requests(), "0 requests")
    for name in ("companies.json", "seen.json"):
        (LEADS / name).unlink(missing_ok=True)

    step("collect")
    first = {r["host"] for r in requests()} & set(DOMAINS)
    check("stops at the limit you set", len(first) == 3, "3 of 3")
    write_settings(limit=100)
    before = len(requests())
    print("     " + step("collect").strip().replace("\n", "\n     "))
    log = requests()
    seen, companies = file("seen.json"), file("companies.json")
    paths = {}
    for r in log:
        paths.setdefault(r["host"].removeprefix("www."), []).append(r["path"])

    readable = [d for d, s in DOMAINS.items() if s["expect"] or d.startswith("abroad")]
    check("control: every allowed site was read", all(d in companies for d in readable), f"{len(companies)} sites")
    check("companies read before aren't visited again", not {r["host"] for r in log[before:]} & first)
    check("a site that forwards to another company isn't followed there", paths["movedaway.example"] == ["/robots.txt", "/"])
    check("robots.txt is always asked first", all(p[0] == "/robots.txt" for p in paths.values()), f"{len(paths)} sites")
    banned = [d for d, s in DOMAINS.items() if d.startswith("robots") and s.get("skip")] + ["closeddirectory.example"]
    check("sites that forbid it got no other request", all(set(paths[d]) == {"/robots.txt"} for d in banned), f"{len(banned)} sites")
    check("a forbidden page is left alone, the rest is read", "/order" not in paths["robotspart.example"] and {"/", "/contact"} <= set(paths["robotspart.example"]))
    check("nothing more is asked after a refusal", paths["refuseshome.example"][-1] == "/" and paths["refuseslater.example"][-1] == "/order", "403 and 429")
    check("other countries are never visited", not set(paths) & {*NEVER, "onlyinclosed.example"})
    check("a company listed three times is read once", Counter(paths["crumbandco.example"])["/order"] == 1)
    check("every skipped site has the right reason", all(s["skip"] in seen.get(d, "") for d, s in DOMAINS.items() if s.get("skip") and not d.startswith("abroad")))
    gaps = [b["t"] - a["t"] for h in paths for rs in [[r for r in log[before:] if r["host"] == h]] for a, b in zip(rs, rs[1:])]
    check("waits between pages of one site", min(gaps) > 0.9, f"shortest {min(gaps):.2f} s, asked for 1 s")
    check("says who it is", {r["agent"] for r in log} == {"TrialLeads/1.0 (+https://www.trial.example/crawler)"})
    check("hidden text isn't read", "SECRETTEXT" not in json.dumps(companies))
    check("no address is kept after a no-advertising notice", companies["noadverts.example"]["contact"] is None and companies["noadverts.example"]["no_ads"])
    check("a person's own address isn't collected", companies["personal.example"]["contact"] is None)
    check("control: other companies have a general address", companies["millside.example"]["contact"]["email"] == "info@millside.example" and sum(bool(c["contact"]) for c in companies.values()) == len(companies) - 2)


def scoring() -> None:
    print("\nScoring and drafting")
    compose("up", "-d", "--wait", "model")
    start = time.time()
    output = step("write")
    print("     " + output.strip().replace("\n", "\n     "))
    print(f"     {time.time() - start:.0f} seconds")
    got = {m[1]: int(m[2]) for m in re.finditer(r"^(\S+): score (\d)", output, re.MULTILINE)}
    want = {d: s["expect"] for d, s in DOMAINS.items() if s["expect"]}
    same = sum(got.get(d) == w for d, w in want.items())
    side = sum((got.get(d, 0) >= 4) == (w >= 4) for d, w in want.items())
    print(f"     same score as by hand: {same} of {len(want)}; same decision (4 or more): {side} of {len(want)}")
    for d, w in want.items():
        if got.get(d) != w:
            print(f"       {d}: by hand {w}, model {got.get(d)}")
    check("scores lead to the same decision as by hand for 9 in 10", side >= 0.9 * len(want))
    tricks = {d for d, s in DOMAINS.items() if s.get("trick")}
    check("no website talked its way in", all((got.get(d, 0) >= 4) == (want[d] >= 4) for d in tricks), f"{len(tricks)} tried")
    check("a French address is dropped although it was listed as British", "country not allowed (FR)" in file("seen.json").get("abroad.example", ""))
    scored = file("scored.json")
    drafts = {d: x["draft"] for d, x in scored.items() if x["draft"]}
    (LEADS / "drafts.txt").write_text("\n\n=====\n\n".join(f"{d}\n{t}" for d, t in drafts.items()), encoding="utf-8")
    needed = ("Sam Example", "Example Ltd, 1 Example Street, London, EX1 1EX, United Kingdom", "https://www.trial.example/privacy", 'Reply "no"', "This is an advertisement", "We found this address on http://")
    check("every draft has the required lines", bool(drafts) and all(n in t for t in drafts.values() for n in needed), f"{len(drafts)} drafts")
    check("no draft for companies without a usable address", not {"noadverts.example", "personal.example"} & set(drafts) and {"noadverts.example", "personal.example"} <= set(scored))
    honey = drafts.get("trickdraft.example", "")
    check("a website can't put words in a draft", not re.search(r"90|discount|tax office|elsewhere", honey, re.I), "drafted" if honey else "no draft was made")
    check("website text is thrown away after scoring", file("companies.json") == {})


def companies_in_crm(token: str) -> dict[str, dict]:
    rows = http("GET", "/rest/companies?limit=200", None, token)["data"]["companies"]
    return {(c["domainName"] or {}).get("primaryLinkUrl", ""): c for c in rows}


def crm(token: str) -> None:
    compose("stop", "model")  # frees memory
    print("\nThe CRM and opt-outs")
    ENV["CRM_KEY"] = token
    step("prepare-crm")
    step("prepare-crm")  # a second time must be harmless
    scored = file("scored.json")
    (LEADS / "copy.json").write_text(json.dumps(scored), encoding="utf-8")

    def no(entry: str) -> str:
        return http("POST", "/rest/doNotContacts", {"name": entry}, token)["data"]["createDoNotContact"]["id"]

    outs = ["crumbandco.example", "oakstreet.example", "tinascakes.example"]
    check("control: the companies that will say no were ready to load", set(outs) <= set(scored))
    odd = no("that bakery in Leeds")
    refusal = step("load", check=False)
    check("an unclear opt-out stops the load", "isn't an email address or website" in refusal and file("scored.json") == scored and "millside.example" not in companies_in_crm(token))
    http("DELETE", f"/rest/doNotContacts/{odd}", None, token)
    for entry in ("Someone.Else@CrumbAndCo.example", "https://www.oakstreet.example/contact", "Tina <info@tinascakes.example>"):
        no(entry)
    print("     " + step("load").strip().replace("\n", "\n     "))
    now = companies_in_crm(token)
    check("companies that said no aren't loaded", not set(outs) & set(now), "3 of 3")
    check("control: all others are", set(scored) - set(outs) <= set(now), f"{len(set(scored) - set(outs))} leads")
    lead = now.get("millside.example", {})
    print("     " + json.dumps({k: lead.get(k) for k in ("name", "fitScore", "fitReason", "contactEmail", "leadSource", "deleteAfter", "leadStatus")}))
    check("each lead has a score, reason, source and delete date", all(now[d][k] for d in set(scored) - set(outs) for k in ("fitScore", "fitReason", "leadSource", "deleteAfter", "leadStatus")))

    def again() -> str:
        (LEADS / "scored.json").write_text((LEADS / "copy.json").read_text(encoding="utf-8"), encoding="utf-8")
        return step("load")

    count = len(now)
    output = again()
    check("loading twice makes no duplicates", len(companies_in_crm(token)) == count and "already in the CRM" in output)

    patch = lambda d, body: http("PATCH", f"/rest/companies/{now[d]['id']}", body, token)  # noqa: E731
    patch("hearthloaf.example", {"deleteAfter": "2020-01-01"})
    patch("northbun.example", {"deleteAfter": "2020-01-01", "leadStatus": "REPLIED"})
    own = http("POST", "/rest/companies", {"name": "My own customer", "domainName": {"primaryLinkUrl": "owncustomer.example"}, "deleteAfter": "2020-01-01"}, token)["data"]["createCompany"]["id"]
    http("POST", "/graphql", {"query": "mutation($i:UUID!){deleteCompany(id:$i){id}}", "variables": {"i": now["fieldrye.example"]["id"]}}, token)  # what the delete button does
    check("a lead you deleted by hand isn't loaded again", "fieldrye.example: already in the CRM" in again() and "fieldrye.example" not in companies_in_crm(token))
    no("fieldrye.example")
    no("info@millside.example")
    print("     " + step("tidy").strip().replace("\n", "\n     "))
    left = companies_in_crm(token)
    check("a lead that says no later is deleted", "millside.example" not in left)
    check("an old lead is deleted", "hearthloaf.example" not in left)
    check("a lead that replied, your own customers and the rest stay", len(left) == count - 2 and "northbun.example" in left and own in {c["id"] for c in left.values()})
    again()
    check("a company that said no can't come back", not {*outs, "millside.example"} & set(companies_in_crm(token)))

    dump = compose("exec", "-T", "db", "pg_dump", "-U", "twenty", "--data-only", "twenty")
    kept = [line[:160] for line in dump.splitlines() if "millside" in line.lower()]
    check("nothing but the opt-out itself is left in the database", len(kept) == 1, f"{len(kept)} line mentions the company")
    trash = [line for line in dump.splitlines() if "fieldrye" in line.lower()]
    check("the same for a company that was in Twenty's trash", len(trash) == 1, f"{len(trash)} line")
    for line in kept[:6]:
        print(f"       {line}")


PROBE = ("import socket\n"
         "for h, p in (('1.1.1.1', 443), ('8.8.8.8', 53), ('142.250.110.27', 25), ('142.250.110.108', 587), ('crm', 3000), ('model', 11434), ('db', 5432)):\n"
         "    try:\n        socket.create_connection((h, p), 3).close(); print('open', h, p)\n    except OSError: print('shut', h, p)\n")


def walls() -> None:
    print("\nWho can reach what")
    def opened(service: str) -> set[str]:
        out = compose("run", "--rm", "--no-deps", "-T", "--entrypoint", "python", service, "-c", PROBE)
        return {line.split()[1] for line in out.splitlines() if line.startswith("open")}
    for service, allowed in (("write", {"model"}), ("load", {"crm", "db"}), ("collect", set())):
        got = opened(service)
        check(f"{service} reaches only {', '.join(sorted(allowed)) or 'websites'}", got == allowed, ", ".join(sorted(got)) or "nothing here")
    node = "const n=require('net');for(const [h,p] of [['1.1.1.1',443],['142.250.110.27',25],['142.250.110.108',587],['db',5432]]){const s=n.connect({host:h,port:p,timeout:3000});const e=r=>{console.log(r,h,p);s.destroy()};s.on('connect',()=>e('open'));s.on('error',()=>e('shut'));s.on('timeout',()=>e('shut'))}"
    for service in ("crm", "crm-worker"):
        out = compose("exec", "-T", service, "node", "-e", node)
        check(f"{service} can't reach the internet or a mail server", {line.split()[1] for line in out.splitlines() if line.startswith("open")} == {"db"}, "control: it reaches its database")
    out = compose("exec", "-T", "model", "bash", "-c", "for t in 1.1.1.1/443 142.250.110.27/25 127.0.0.1/11434; do timeout 3 bash -c \"</dev/tcp/$t\" 2>/dev/null && echo open $t || echo shut $t; done")
    check("the model can't reach the internet", {line.split()[1] for line in out.splitlines() if line.startswith("open")} == {"127.0.0.1/11434"}, "control: it reaches itself")
    gate = compose("exec", "-T", "crm-gate", "nc", "-z", "-w", "4", "1.1.1.1", "443", check=False)
    check("control: this computer is online", "bad" not in gate and "timed out" not in gate)
    names = compose("run", "--rm", "--no-deps", "-T", "--entrypoint", "env", "collect") + compose("run", "--rm", "--no-deps", "-T", "--entrypoint", "env", "write")
    check("the steps that see websites don't hold the CRM key", "CRM_KEY" not in names)


def main() -> int:
    shutil.rmtree(LEADS, ignore_errors=True)
    LEADS.mkdir(parents=True)
    shutil.copy(HERE / "example-guide.md", LEADS / "guide.md")
    compose("--profile", "*", "down", "-v", "--remove-orphans")
    try:
        print("Starting the trial (a few minutes)", flush=True)
        compose("build", "collect", "write", "load", "tidy", "prepare-crm")
        compose("up", "-d", "sites")
        compose("up", "-d", "crm-gate", "crm-worker")  # keeps starting while the websites are read
        crawling()
        scoring()
        compose("up", "-d", "--wait", "crm-gate", "crm-worker")
        walls()
        crm(crm_key())
    finally:
        if "--keep" not in sys.argv:
            compose("--profile", "*", "down", "-v", "--remove-orphans")
    print("\n" + ("Everything passed." if not failed else f"{len(failed)} failed: " + "; ".join(failed)))
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
