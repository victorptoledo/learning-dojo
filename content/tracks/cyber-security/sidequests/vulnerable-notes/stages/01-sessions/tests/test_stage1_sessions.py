"""Stage 1 contract: session cookies, session fixation, logout and CSRF."""

from http.cookies import SimpleCookie

from app import ORIGIN


def cookie_attributes(response):
    header = response.headers["set-cookie"]
    parsed = SimpleCookie()
    parsed.load(header)
    return parsed["sid"], header.lower()


def test_login_sets_a_hardened_session_cookie(world):
    response = world.client().post(
        "/login", json={"username": "alice", "password": "correct horse 1"}
    )
    assert response.status_code == 303
    morsel, header = cookie_attributes(response)
    assert len(morsel.value) >= 32
    assert "httponly" in header
    assert "secure" in header
    assert "samesite=lax" in header or "samesite=strict" in header
    assert morsel["path"] == "/"


def test_a_wrong_password_logs_nobody_in(world):
    client = world.client()
    response = client.post("/login", json={"username": "alice", "password": "nope"})
    assert response.status_code == 401
    assert "set-cookie" not in response.headers
    assert client.get("/me").status_code == 401


def test_a_planted_session_id_is_replaced_at_login(world):
    attacker = world.client()
    planted = "attacker-chose-this-session-id-0123456789"
    victim = world.client()
    victim.cookies.set("sid", planted, domain="notes.example")
    victim.post("/login", json={"username": "alice", "password": "correct horse 1"})
    assert victim.cookies.get("sid") != planted
    attacker.cookies.set("sid", planted)
    assert attacker.get("/me").status_code == 401, (
        "the attacker's id must not become alice's session"
    )


def test_logging_in_again_ends_the_old_session(world):
    client = world.logged_in()
    old = client.cookies.get("sid")
    client.post("/login", json={"username": "alice", "password": "correct horse 1"})
    stale = world.client()
    stale.cookies.set("sid", old)
    assert stale.get("/me").status_code == 401


def test_logout_ends_the_session_on_the_server(world):
    client = world.logged_in()
    sid = client.cookies.get("sid")
    assert client.post("/logout").status_code == 204
    replay = world.client()
    replay.cookies.set("sid", sid)
    assert replay.get("/me").status_code == 401, (
        "a stolen cookie must not outlive the logout"
    )


def test_adding_a_note_needs_the_csrf_token(world):
    client = world.logged_in()
    token = world.csrf(client)
    ok = client.post(
        "/notes",
        json={"title": "t", "body": "b"},
        headers={"X-CSRF-Token": token, "Origin": ORIGIN},
    )
    assert ok.status_code == 201
    assert (
        client.post(
            "/notes", json={"title": "t", "body": "b"}, headers={"X-CSRF-Token": token}
        ).status_code
        == 201
    )
    forged = client.post("/notes", json={"title": "pwned", "body": "b"})
    assert forged.status_code == 403
    wrong = client.post(
        "/notes",
        json={"title": "pwned", "body": "b"},
        headers={"X-CSRF-Token": token[:-1] + "x"},
    )
    assert wrong.status_code == 403


def test_a_request_from_another_origin_is_refused(world):
    client = world.logged_in()
    token = world.csrf(client)
    evil = client.post(
        "/notes",
        json={"title": "pwned", "body": "b"},
        headers={"X-CSRF-Token": token, "Origin": "https://evil.example"},
    )
    assert evil.status_code == 403
    titles = [n["title"] for n in client.get("/notes").json()]
    assert "pwned" not in titles


def test_each_session_has_its_own_token(world):
    alice = world.logged_in("alice")
    bob = world.logged_in("bob")
    assert world.csrf(alice) != world.csrf(bob)
    response = bob.post(
        "/notes",
        json={"title": "x", "body": "y"},
        headers={"X-CSRF-Token": world.csrf(alice)},
    )
    assert response.status_code == 403
