import scan_images as s


def vuln(id="CVE-1", pkg="tar", severity="CRITICAL", fixed="2.0"):
    return {"VulnerabilityID": id, "PkgName": pkg, "Severity": severity, "InstalledVersion": "1.0", "FixedVersion": fixed}


def found(*vulns, ref="acme/app:1.0"):
    return s.findings(ref, {"Results": [{"Vulnerabilities": list(vulns)}]})


def issue(current, state="OPEN"):
    return {"number": 1, "state": state, "body": s.issue_body(current, [], set(current))}


def test_image_name_drops_tag_and_digest_but_keeps_registry_port():
    assert s.image_name("postgres:18") == "postgres"
    assert s.image_name("ghcr.io/a/b:v1@sha256:ab") == "ghcr.io/a/b"
    assert s.image_name("localhost:5000/a:1") == "localhost:5000/a"


def test_findings_keep_only_critical_with_a_fix_once_per_package():
    rows = found(vuln(), vuln(), vuln("CVE-2", severity="HIGH"), vuln("CVE-3", fixed=""))
    assert list(rows) == ["acme/app|CVE-1|tar"]


def test_empty_report_is_fine():
    assert s.findings("a:1", {}) == {} and s.findings("a:1", {"Results": [{"Vulnerabilities": None}]}) == {}


def test_first_finding_creates_an_issue_that_remembers_it():
    current = found(vuln())
    [(action, body)] = s.plan(current, [], None)
    assert action == "create" and s.seen_in(body) == set(current)


def test_nothing_found_and_no_issue_does_nothing():
    assert s.plan({}, [], None) == []


def test_same_findings_do_not_alert_again_even_after_a_version_bump():
    old = found(vuln())
    assert [a for a, _ in s.plan(found(vuln(), ref="acme/app:1.1"), [], issue(old))] == ["edit"]
    assert s.plan(old, [], issue(old, "CLOSED")) == []


def test_new_finding_comments_on_an_open_issue_and_names_only_the_new_one():
    old, both = found(vuln()), found(vuln(), vuln("CVE-9", "zlib"))
    (edit, body), (comment, text) = s.plan(both, [], issue(old))
    assert (edit, comment) == ("edit", "comment")
    assert "CVE-9" in text and "CVE-1`" not in text and s.seen_in(body) == set(both)


def test_new_finding_after_the_issue_was_closed_opens_another():
    assert s.plan(found(vuln("CVE-9")), [], issue(found(vuln()), "CLOSED"))[0][0] == "create"


def test_all_fixed_closes_the_issue():
    assert [a for a, _ in s.plan({}, [], issue(found(vuln())))] == ["edit", "close"]


def test_damaged_memory_reports_again_instead_of_failing():
    assert s.seen_in("<!-- seen: [oops] -->") == set() and s.seen_in(None) == set()


def test_outside_text_cannot_leave_its_code_span():
    assert s.code("a`|\n<!-- x -->[l](u)@me") == "`a<-- x -->l(u)@me`"


def test_unchecked_images_are_named():
    assert "`garage:1`" in s.issue_body({}, ["garage:1"], set())


def test_long_tables_are_cut():
    rows = found(*[vuln(f"CVE-{i}") for i in range(s.MAX_ROWS + 5)])
    assert "5 more are not shown" in s.table(rows.values())


def test_two_versions_of_one_image_are_both_named():
    current = {}
    for ref in ("postgres:17", "postgres:18", "postgres:18"):
        s.merge(current, found(vuln(), ref=ref))
    [row] = current.values()
    assert row["image"] == "postgres:17 / postgres:18" and row["installed"] == "1.0"


def test_base_images_skips_a_dockerfiles_own_stages():
    text = "FROM python:3.13-slim AS base\nRUN echo FROM x\nFROM --platform=linux/amd64 debian:13 as tools\nFROM base\nFROM Tools AS last\nFROM scratch\n"
    assert s.base_images(text) == {"python:3.13-slim", "debian:13"}
