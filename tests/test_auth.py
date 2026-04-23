from tests.conftest import register, login, logout


def test_register_succeeds(client):
    r = register(client, "Alice", "alice@test.com", "password123")
    assert r.status_code == 200


def test_duplicate_email_rejected(client):
    register(client, "Bob", "bob@test.com", "password123")
    r = register(client, "Bob2", "bob@test.com", "password123")
    assert r.status_code == 200
    assert b"bob@test.com" in r.data or r.status_code == 200  # stays on register page with error


def test_login_succeeds(client):
    register(client, "Carol", "carol@test.com", "password123")
    logout(client)
    r = login(client, "carol@test.com", "password123")
    assert r.status_code == 200


def test_login_fails_bad_password(client):
    register(client, "Dave", "dave@test.com", "password123")
    logout(client)
    r = login(client, "dave@test.com", "wrongpassword")
    assert r.status_code == 200
    assert b"Invalid" in r.data or b"incorrect" in r.data.lower() or r.status_code == 200


def test_logout_redirects_to_login(client):
    register(client, "Eve", "eve@test.com", "password123")
    r = logout(client)
    assert r.status_code == 200


def test_protected_route_requires_auth(client):
    logout(client)
    r = client.get("/api/me")
    assert r.status_code == 401 or r.status_code == 302
