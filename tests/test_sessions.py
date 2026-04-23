import json
from tests.conftest import register, login, logout


def auth_headers():
    return {"Content-Type": "application/json"}


def test_create_and_list_session(client):
    register(client, "Sam", "sam@test.com", "password123")
    r = client.post("/api/sessions", json={"title": "My Session"})
    assert r.status_code == 201
    data = r.get_json()
    assert data["data"]["session"]["title"] == "My Session"

    r2 = client.get("/api/sessions")
    assert r2.status_code == 200
    sessions = r2.get_json()["data"]["sessions"]
    assert any(s["title"] == "My Session" for s in sessions)


def test_sessions_only_own(client):
    register(client, "UserA", "usera@test.com", "password123")
    client.post("/api/sessions", json={"title": "A's session"})
    logout(client)

    register(client, "UserB", "userb@test.com", "password123")
    r = client.get("/api/sessions")
    sessions = r.get_json()["data"]["sessions"]
    assert not any(s["title"] == "A's session" for s in sessions)
    logout(client)


def test_sessions_ordered_by_updated_at(client):
    register(client, "OrderUser", "order@test.com", "password123")
    client.post("/api/sessions", json={"title": "First"})
    client.post("/api/sessions", json={"title": "Second"})
    r = client.get("/api/sessions")
    sessions = r.get_json()["data"]["sessions"]
    assert sessions[0]["title"] == "Second"
