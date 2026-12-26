from datetime import date

import discover

TODAY = date(2026, 12, 26)


def meta(**over):
    m = {"repo": "a/b", "license": "MIT", "pushed": "2026-12-01", "archived": False, "fork": False, "size_kb": 5000}
    return {**m, **over}


def test_healthy_repo_has_no_flags():
    assert discover.flags(meta(), TODAY) == []


def test_stale_after_180_days():
    assert discover.flags(meta(pushed="2026-06-29"), TODAY) == []
    assert discover.flags(meta(pushed="2026-06-28"), TODAY) == ["stale: last push 2026-06-28"]


def test_missing_or_unrecognized_license():
    assert discover.flags(meta(license=None), TODAY) == ["no license detected"]
    assert discover.flags(meta(license="NOASSERTION"), TODAY) == ["license not recognized by GitHub"]


def test_archived_fork_and_tiny():
    assert discover.flags(meta(archived=True, fork=True, size_kb=10), TODAY) == [
        "archived", "fork", "tiny: 10 KB",
    ]


def test_check_catalog_covers_all_but_dropped(tmp_path, monkeypatch):
    (tmp_path / "projects").mkdir()
    (tmp_path / "projects" / "dev.yaml").write_text(
        "title: Dev\nprojects:\n"
        "  - {name: Ok, repo: a/ok, status: candidate}\n"
        "  - {name: Old, repo: a/old, status: candidate}\n"
        "  - {name: Moved, repo: a/moved, status: candidate}\n"
        "  - {name: Gone, repo: a/gone, status: candidate}\n"
        "  - {name: Mine, repo: a/mine}\n"
        "  - {name: Noted, repo: a/noted, notes: 'License: custom, read by hand'}\n"
        "  - {name: NotedOld, repo: a/notedold, notes: 'License: custom'}\n"
        "  - {name: Dropped, repo: a/dropped, status: dropped}\n",
        encoding="utf-8",
    )
    metas = {
        "a/ok": meta(repo="A/OK"),
        "a/old": meta(repo="a/old", archived=True),
        "a/moved": meta(repo="b/moved"),
        "a/mine": meta(repo="a/mine", license=None),
        "a/noted": meta(repo="a/noted", license="NOASSERTION"),
        "a/notedold": meta(repo="a/notedold", license=None, archived=True),
    }
    monkeypatch.setattr(discover, "DATA", tmp_path)
    monkeypatch.setattr(discover, "metadata", metas.get)
    checked, flagged = discover.check_catalog(TODAY)
    assert checked == 7
    assert {f["repo"]: f["flags"] for f in flagged} == {
        "a/old": ["archived"],
        "a/moved": ["moved to b/moved"],
        "a/mine": ["no license detected"],
        "a/notedold": ["archived"],
        "a/gone": ["lookup failed (deleted, private or API error)"],
    }
