import pytest
from app.config import settings


def test_production(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("FLASK_DEBUG", "1")
    with pytest.raises(RuntimeError):
        settings()
    monkeypatch.setenv("FLASK_DEBUG", "0")
    monkeypatch.setenv("FRONTEND_URL", "https://sample.example.org")
    monkeypatch.setenv("DB_CA", "ca.pem")
    config = settings()
    assert config["JWT_COOKIE_SECURE"]
    assert config["SQLALCHEMY_ENGINE_OPTIONS"]["connect_args"]["ssl_verify_identity"]


def test_body_limit(client):
    from conftest import register, headers
    from io import BytesIO
    register(client)
    result = client.post("/api/v1/resumes", data={"file": (BytesIO(b"x" * 5400000), "bad.pdf")},
                         headers=headers(client))
    assert result.status_code == 413
