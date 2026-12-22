import pytest

from app import create_app, limiter, mailer
from app.db import get_db


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False,
                      "DATABASE": str(tmp_path / "test.db")})
    limiter.enabled = False
    return app.test_client()


def login(client, email="a@example.com"):
    user = {"name": "Asha", "email": email, "password": "password123"}
    client.post("/api/register", json=user)
    assert client.post("/api/login", json=user).status_code == 200


def add(client):
    return client.post("/api/contacts", json={"name": "Mother", "email": "m@example.com"})


def test_sos_needs_login(client):
    assert client.post("/api/sos", json={}).status_code == 401


def test_sos_with_and_without_location(client, monkeypatch):
    links = []
    monkeypatch.setattr(mailer, "send_alert", lambda to, name, link: links.append(link))
    login(client)
    add(client)
    r = client.post("/api/sos", json={"latitude": 23.0, "longitude": 72.5})
    assert r.json["status"] == "sent" and "23.0,72.5" in links[0]
    r = client.post("/api/sos", json={})
    assert r.json["status"] == "sent" and links[1] is None


def test_email_failure_is_not_shown_as_sent(client, monkeypatch):
    def broken(*args):
        raise OSError
    monkeypatch.setattr(mailer, "send_alert", broken)
    login(client)
    add(client)
    assert client.post("/api/sos", json={}).json["status"] == "failed"


def test_contact_limit_and_privacy(client):
    login(client)
    for _ in range(5):
        assert add(client).status_code == 201
    assert add(client).status_code == 400
    first = client.get("/api/contacts").json[0]["id"]
    client.post("/api/logout")
    login(client, "b@example.com")
    assert client.delete(f"/api/contacts/{first}").status_code == 404


def test_admin_page_is_for_admins_only(client):
    login(client)
    assert client.get("/api/admin/summary").status_code == 403
    with client.application.app_context():
        db = get_db()
        db.execute("INSERT INTO admins (user_id) SELECT id FROM users")
        db.commit()
    assert client.get("/api/admin/summary").json["totals"]["Users"] == 1


def test_reports_are_private_and_admin_can_update(client):
    login(client)
    report = {"kind": "Stalking", "description": "A man followed me"}
    assert client.post("/api/incidents", json=report).status_code == 201
    assert client.get("/api/admin/incidents").status_code == 403
    client.post("/api/logout")
    login(client, "b@example.com")
    assert client.get("/api/incidents").json == []
    with client.application.app_context():
        db = get_db()
        db.execute("INSERT INTO admins (user_id) SELECT id FROM users WHERE email = 'b@example.com'")
        db.commit()
    first = client.get("/api/admin/incidents").json[0]["id"]
    assert client.put(f"/api/admin/incidents/{first}", json={"status": "resolved"}).status_code == 200
