"""Stage 4 contract: security headers with a CSP nonce, and API tokens checked the way the server decides."""

import base64
import hashlib
import hmac
import json
import re

import pytest
from app import ORIGIN


def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def token(world, header=None, claims=None, secret=None, sign=True):
    header = {"alg": "HS256", "typ": "JWT"} if header is None else header
    base = {
        "iss": ORIGIN,
        "aud": "notes-api",
        "sub": str(world.users["alice"]),
        "iat": world.now,
        "exp": world.now + 900,
    }
    body = base | (claims or {})
    body = {k: v for k, v in body.items() if v is not None}
    signing = f"{b64(json.dumps(header).encode())}.{b64(json.dumps(body).encode())}"
    signature = (
        hmac.new(secret or world.secret, signing.encode(), hashlib.sha256).digest()
        if sign
        else b""
    )
    return f"{signing}.{b64(signature)}"


def api(world, value):
    return world.client().get(
        "/api/notes", headers={"Authorization": f"Bearer {value}"}
    )


def test_every_response_has_the_security_headers(world):
    for response in [
        world.client().get("/me"),
        world.client().get("/files/report.txt"),
        world.client().get("/nowhere"),
    ]:
        assert response.headers["strict-transport-security"].startswith("max-age=")
        assert (
            int(
                re.search(
                    r"max-age=(\d+)", response.headers["strict-transport-security"]
                ).group(1)
            )
            >= 31536000
        )
        assert response.headers["x-content-type-options"] == "nosniff"
        assert response.headers["referrer-policy"] in (
            "no-referrer",
            "strict-origin-when-cross-origin",
            "same-origin",
        )
        assert "frame-ancestors 'none'" in response.headers["content-security-policy"]


def test_the_page_runs_only_its_own_script(world):
    client = world.logged_in()
    note = client.post(
        "/notes",
        json={"title": "t", "body": "b"},
        headers={"X-CSRF-Token": world.csrf(client)},
    ).json()["id"]
    first = client.get(f"/notes/{note}/page")
    second = client.get(f"/notes/{note}/page")
    policy = first.headers["content-security-policy"]
    nonce = re.search(r"script-src 'nonce-([A-Za-z0-9_-]{16,})'", policy).group(1)
    assert f'<script nonce="{nonce}">' in first.text
    assert "unsafe-inline" not in policy and "default-src 'none'" in policy
    assert nonce not in second.headers["content-security-policy"], (
        "a new nonce for every response"
    )


def test_a_good_token_reads_the_notes(world):
    client = world.logged_in()
    client.post(
        "/notes",
        json={"title": "mine", "body": "b"},
        headers={"X-CSRF-Token": world.csrf(client)},
    )
    issued = client.post("/api/token").json()["token"]
    response = api(world, issued)
    assert response.status_code == 200
    assert [n["title"] for n in response.json()] == ["mine"]
    assert (
        api(world, token(world, claims={"aud": ["other-api", "notes-api"]})).status_code
        == 200
    )


@pytest.mark.parametrize(
    ("header", "claims", "why"),
    [
        ({"alg": "none", "typ": "JWT"}, None, "alg none"),
        ({"alg": "None"}, None, "alg None"),
        ({"alg": "HS512", "typ": "JWT"}, None, "another algorithm"),
        ({"alg": "RS256", "typ": "JWT"}, None, "an asymmetric algorithm"),
        ({"alg": "HS256", "typ": "JWT", "crit": ["exp"]}, None, "a critical extension"),
        ({"alg": "HS256", "typ": "at+jwt"}, None, "another token type"),
        (None, {"aud": "admin-api"}, "another audience"),
        (None, {"iss": "https://evil.example"}, "another issuer"),
        (None, {"exp": 1_800_000_000 - 31}, "expired"),
        (None, {"exp": None}, "no expiry"),
        (None, {"exp": "2100-01-01"}, "an expiry that is not a number"),
        (None, {"nbf": 1_800_000_000 + 31}, "not valid yet"),
        (None, {"sub": None}, "no subject"),
    ],
)
def test_bad_tokens_are_refused(world, header, claims, why):
    signed = token(world, header=header, claims=claims)
    assert api(world, signed).status_code == 401, why
    unsigned = token(world, header=header, claims=claims, sign=False)
    assert api(world, unsigned).status_code == 401, why


def test_leeway_of_thirty_seconds(world):
    assert api(world, token(world, claims={"exp": world.now - 30})).status_code == 200
    assert api(world, token(world, claims={"nbf": world.now + 30})).status_code == 200


def test_signatures_are_checked(world):
    assert api(world, token(world, secret=b"x" * 32)).status_code == 401
    good = token(world)
    header, payload, signature = good.split(".")
    forged = json.loads(base64.urlsafe_b64decode(payload + "=="))
    forged["sub"] = str(world.users["bob"])
    assert (
        api(
            world, f"{header}.{b64(json.dumps(forged).encode())}.{signature}"
        ).status_code
        == 401
    )


@pytest.mark.parametrize(
    "value",
    ["", "a.b", "a.b.c.d", "!!!.???.***", "eyJ9.eyJ9.", "bm90IGpzb24.bm90IGpzb24.c2ln"],
)
def test_garbage_is_a_401_not_a_crash(world, value):
    assert api(world, value).status_code == 401
