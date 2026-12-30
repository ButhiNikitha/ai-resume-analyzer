from conftest import headers, register

API = "/api/v1/"


def test_auth(client):
    assert client.get(API + "health").json == {"status": "ok"}
    assert client.get(API + "profile").status_code == 401
    data = register(client)
    assert client.get_cookie("access_token_cookie").http_only
    assert client.post(API + "register", json=data).status_code == 409
    assert client.post(API + "logout").status_code == 401
    assert client.post(API + "refresh", headers=headers(client, "refresh")).status_code == 200
    assert client.patch(API + "profile", headers=headers(client), json={"name":"Updated"}).json["name"] == "Updated"
    assert client.post(API + "logout", headers=headers(client)).status_code == 200
    assert client.get(API + "profile").status_code == 401
    assert client.post(API + "login", json=data).status_code == 200
    assert client.patch(API + "password", headers=headers(client),
                        json=dict(current=data["password"], password="another-password")).status_code == 200
    assert client.post(API + "login", json=data).status_code == 401


def test_origin(client):
    response = client.post(API + "register", headers={"Origin":"https://untrusted.example"}, json={})
    assert response.status_code == 403
    assert "Access-Control-Allow-Origin" not in response.headers


def test_replay_after_logout(client):
    register(client)
    stolen = client.get_cookie("access_token_cookie").value
    assert client.post(API + "logout", headers=headers(client)).status_code == 200
    client.set_cookie("access_token_cookie", stolen)
    assert client.get(API + "profile").status_code == 401


def test_limits():
    from app import create_app
    app = create_app(dict(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite://",
                          SQLALCHEMY_ENGINE_OPTIONS={}, RATELIMIT_ENABLED=True))
    client = app.test_client()
    for _ in range(5):
        assert client.post(API + "register", json={}).status_code == 400
    assert client.post(API + "register", json={}).status_code == 429
