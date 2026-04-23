from tests.conftest import register, login, logout


def _new_session(client, title="Chat"):
    r = client.post("/api/sessions", json={"title": title})
    return r.get_json()["data"]["session"]["id"]


def test_send_message_stores_both(client):
    register(client, "Msg1", "msg1@test.com", "password123")
    sid = _new_session(client)
    r = client.post(f"/api/sessions/{sid}/messages", json={"content": "Hello"})
    assert r.status_code == 201
    msgs = r.get_json()["data"]["messages"]
    assert len(msgs) == 2
    assert msgs[0]["role"] == "user"
    assert msgs[0]["content"] == "Hello"
    assert msgs[1]["role"] == "assistant"
    assert msgs[1]["content"] == "Message received"


def test_sequence_numbers_increment(client):
    register(client, "Msg2", "msg2@test.com", "password123")
    sid = _new_session(client)
    client.post(f"/api/sessions/{sid}/messages", json={"content": "First"})
    r = client.post(f"/api/sessions/{sid}/messages", json={"content": "Second"})
    msgs = r.get_json()["data"]["messages"]
    assert msgs[0]["sequence_no"] == 3
    assert msgs[1]["sequence_no"] == 4


def test_empty_content_rejected(client):
    register(client, "Msg3", "msg3@test.com", "password123")
    sid = _new_session(client)
    r = client.post(f"/api/sessions/{sid}/messages", json={"content": "   "})
    assert r.status_code == 400


def test_cross_user_session_access_blocked(client):
    register(client, "Xa", "xa@test.com", "password123")
    sid = _new_session(client)
    logout(client)

    register(client, "Xb", "xb@test.com", "password123")
    r = client.get(f"/api/sessions/{sid}/messages")
    assert r.status_code == 404

    r2 = client.post(f"/api/sessions/{sid}/messages", json={"content": "attack"})
    assert r2.status_code == 404
    logout(client)


def test_session_title_renamed_on_first_message(client):
    register(client, "Rename", "rename@test.com", "password123")
    sid = _new_session(client, "New Chat")
    client.post(f"/api/sessions/{sid}/messages", json={"content": "How do I reset my router?"})
    r = client.get("/api/sessions")
    sessions = r.get_json()["data"]["sessions"]
    match = next((s for s in sessions if s["id"] == sid), None)
    assert match and match["title"] == "How do I reset my router?"
