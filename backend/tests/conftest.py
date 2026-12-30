import pytest
from app import create_app, db


@pytest.fixture()
def app():
    app = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite://",
                          SQLALCHEMY_ENGINE_OPTIONS={}, RATELIMIT_ENABLED=False))
    with app.app_context():
        db.create_all()
    return app


@pytest.fixture()
def client(app):
    return app.test_client()


def headers(client, token="access"):
    return {"X-CSRF-TOKEN": client.get_cookie(f"csrf_{token}_token").value}


def register(client, email="test@example.org"):
    data = dict(name="Test Student", email=email, password="synthetic-password")
    assert client.post("/api/v1/register", json=data).status_code == 201
    return data
