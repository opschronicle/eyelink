import pytest
from app import create_app
from app.extensions import db as _db


@pytest.fixture(scope="session")
def app():
    app = create_app()
    app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
        WTF_CSRF_ENABLED=False,
        WTF_CSRF_CHECK_DEFAULT=False,
        SECURITY_WTF_CSRF_ENABLED=False,
    )
    with app.app_context():
        _db.create_all()
        yield app


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def runner(app):
    return app.test_cli_runner()


def register(client, name, email, password):
    return client.post("/register", data={
        "name": name,
        "email": email,
        "password": password,
        "password_confirm": password,
    }, follow_redirects=True)


def login(client, email, password):
    return client.post("/login", data={
        "email": email,
        "password": password,
    }, follow_redirects=True)


def logout(client):
    return client.get("/logout", follow_redirects=True)
