from tests.conftest import register, login, logout


def test_full_flow_register_chat_logout_restore(client):
    # Register + auto-login
    register(client, "E2E User", "e2e@test.com", "password123")

    # Create session and send message
    r = client.post("/api/sessions", json={"title": "New Chat"})
    sid = r.get_json()["data"]["session"]["id"]
    client.post(f"/api/sessions/{sid}/messages", json={"content": "Test message"})

    # Logout
    logout(client)

    # Login again
    login(client, "e2e@test.com", "password123")

    # Sessions are still there
    r = client.get("/api/sessions")
    sessions = r.get_json()["data"]["sessions"]
    assert any(s["id"] == sid for s in sessions)

    # Messages are still there
    r = client.get(f"/api/sessions/{sid}/messages")
    msgs = r.get_json()["data"]["messages"]
    assert len(msgs) == 2
    assert msgs[0]["content"] == "Test message"
    assert msgs[1]["content"] == "Message received"
