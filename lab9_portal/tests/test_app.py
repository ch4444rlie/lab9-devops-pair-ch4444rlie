"""Tests CI runs on every pull request. Story #1 and #2 add their own tests here."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as portal  # noqa: E402


def client():
    portal.app.config["TESTING"] = True
    return portal.app.test_client()


def login(c, user):
    return c.post("/login", data={"username": user, "password": portal.PASSWORD}, follow_redirects=True)


def test_healthz_is_ok():
    for path in ("/health", "/healthz"):
        r = client().get(path)
        assert r.status_code == 200
        assert r.get_json()["status"] == "ok"


def test_version_reports_the_deployed_commit_and_build_time(monkeypatch):
    monkeypatch.setenv("GIT_SHA", "abcdef1234567")
    monkeypatch.setenv("BUILD_TIME", "2026-12-03T01:00:00Z")

    response = client().get("/version")

    assert response.status_code == 200
    assert response.get_json() == {"sha": "abcdef1", "built": "2026-12-03T01:00:00Z"}


def test_home_requires_login():
    r = client().get("/")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_wrong_password_is_rejected():
    r = client().post("/login", data={"username": "ana", "password": "nope"})
    assert b"Wrong user or password" in r.data


def test_rbac_analyst_sees_masked_email():
    c = client()
    page = login(c, "ana").data.decode()
    assert "m***@example.com" in page and "mary.smith@example.com" not in page


def test_abac_eu_analyst_sees_only_eu_rows():
    c = client()
    page = login(c, "eva").data.decode()
    assert "Aoife Murphy" in page and "Mary Smith" not in page


def test_only_owner_and_steward_read_audit():
    c = client()
    login(c, "ana")
    assert c.get("/audit").status_code == 403
    c2 = client()
    login(c2, "sam")
    assert c2.get("/audit").status_code == 200


def test_csv_export_eu_analyst_gets_only_eu_rows_masked():
    c = client()
    login(c, "eva")
    r = c.get("/export.csv")
    assert r.status_code == 200 and r.mimetype == "text/csv"
    text = r.data.decode()
    lines = text.strip().splitlines()
    assert lines[0] == "id,name,email,region,lifetime_value"
    assert len(lines) == 5 and all(",EU," in line for line in lines[1:])
    assert "a***@example.ie" in text and "aoife.m@example.ie" not in text


def test_csv_export_requires_login():
    r = client().get("/export.csv")
    assert r.status_code == 302 and "/login" in r.headers["Location"]
