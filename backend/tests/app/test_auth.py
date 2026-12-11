from app.security import hash_password, verify_password


def signup(c, email="a@example.com", password="a long password 1", name="Asha"):
    return c.post("/auth/signup", json={"email": email, "name": name, "password": password})


def test_password_hash_roundtrip():
    h = hash_password("hunter2hunter2")
    assert h.startswith("scrypt$") and "hunter2" not in h
    assert verify_password("hunter2hunter2", h)
    assert not verify_password("wrong", h)
    assert not verify_password("x", "garbage")
    assert hash_password("same") != hash_password("same")  # random salt


def test_signup_login_me_logout(client):
    r = signup(client, "flow@example.com")
    assert r.status_code == 200 and r.json()["email"] == "flow@example.com"
    assert "password" not in r.text
    assert client.get("/auth/me").json()["name"] == "Asha"

    assert client.post("/auth/logout").status_code == 200
    assert client.get("/auth/me").status_code == 401

    r = client.post("/auth/login", json={"email": "FLOW@example.com", "password": "a long password 1"})
    assert r.status_code == 200
    assert client.get("/auth/me").status_code == 200


def test_session_cookie_is_httponly(client):
    r = signup(client, "cookie@example.com")
    cookie = r.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=lax" in cookie


def test_signup_validation(client):
    assert signup(client, "not-an-email").status_code == 422
    assert signup(client, "short@example.com", password="short").status_code == 422
    assert signup(client, "dupe@example.com").status_code == 200
    client.post("/auth/logout")
    assert signup(client, "dupe@example.com").status_code == 409


def test_login_failure_is_generic(client):
    signup(client, "real@example.com")
    client.post("/auth/logout")
    bad_pw = client.post("/auth/login", json={"email": "real@example.com", "password": "nope nope nope"})
    no_user = client.post("/auth/login", json={"email": "ghost@example.com", "password": "nope nope nope"})
    assert bad_pw.status_code == no_user.status_code == 401
    assert bad_pw.json() == no_user.json()


def test_login_is_rate_limited(client):
    for _ in range(8):
        assert client.post("/auth/login", json={"email": "rl@example.com", "password": "bad bad bad"}).status_code == 401
    assert client.post("/auth/login", json={"email": "rl@example.com", "password": "bad bad bad"}).status_code == 429
