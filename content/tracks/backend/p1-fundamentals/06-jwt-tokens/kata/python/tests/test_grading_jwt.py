import base64
import hmac
import json
import re
from datetime import UTC, datetime, timedelta

import pytest
from claims import Claims, InvalidToken
from jwt_service import JwtService

SECRET = b"dojo-test-secret-with-at-least-32-bytes!"
NOW = datetime(2026, 11, 14, 10, tzinfo=UTC)
QUARTER = timedelta(minutes=15)


def at(moment=NOW, secret=SECRET):
    return JwtService(secret, lambda: moment)


def encode(data):
    raw = data if isinstance(data, bytes) else json.dumps(data).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def decode(part):
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


def signed(header, payload):
    """A token with a correct signature, whatever it says."""
    text = f"{encode(header)}.{encode(payload)}"
    return f"{text}.{encode(hmac.digest(SECRET, text.encode(), 'sha256'))}"


def reason(service, token):
    with pytest.raises(InvalidToken) as refused:
        service.verify(token)
    return refused.value.reason


def test_a_token_has_three_base64url_parts_with_the_standard_header():
    parts = at().issue("ada", ["USER"], QUARTER).split(".")
    assert len(parts) == 3
    assert json.loads(decode(parts[0])) == {"alg": "HS256", "typ": "JWT"}
    for part in parts:
        assert re.fullmatch(r"[\w-]+", part), f"base64url without padding: {part}"


def test_the_payload_is_readable_by_anyone():
    token = at().issue("ada", ["USER", "ADMIN"], QUARTER)
    assert json.loads(decode(token.split(".")[1])) == {
        "sub": "ada",
        "exp": int((NOW + QUARTER).timestamp()),
        "roles": ["USER", "ADMIN"],
    }


def test_the_signature_is_hmac_sha256_of_header_dot_payload():
    text, _, signature = at().issue("ada", [], QUARTER).rpartition(".")
    assert decode(signature) == hmac.digest(SECRET, text.encode(), "sha256")


def test_a_valid_token_gives_back_its_claims():
    token = at().issue("linus", ["USER"], QUARTER)
    claims = at(NOW + timedelta(minutes=1)).verify(token)
    assert claims == Claims("linus", NOW + QUARTER, ("USER",))


def test_a_token_without_roles_has_none():
    token = signed({"alg": "HS256"}, {"sub": "ada", "exp": int(NOW.timestamp()) + 60})
    assert at().verify(token).roles == ()


def test_an_expired_token_is_refused():
    token = at().issue("ada", [], QUARTER)
    assert reason(at(NOW + QUARTER), token) == "expired"
    assert reason(at(NOW + timedelta(hours=1)), token) == "expired"
    at(NOW + QUARTER - timedelta(seconds=1)).verify(token)


def test_a_tampered_payload_is_refused():
    header, _, signature = at().issue("ada", ["USER"], QUARTER).split(".")
    forged = encode({"sub": "ada", "exp": int(NOW.timestamp()) + 900, "roles": ["ADMIN"]})
    assert reason(at(), f"{header}.{forged}.{signature}") == "bad signature"


def test_a_missing_or_short_signature_is_refused():
    text, _, signature = at().issue("ada", ["USER"], QUARTER).rpartition(".")
    assert reason(at(), f"{text}.") == "bad signature"
    assert reason(at(), f"{text}.{signature[:20]}") == "bad signature"


def test_a_token_signed_with_another_key_is_refused():
    other = at(secret=b"another-secret-that-is-also-long-enough")
    assert reason(at(), other.issue("ada", [], QUARTER)) == "bad signature"


def test_the_none_algorithm_is_refused():
    payload = {"sub": "root", "exp": int(NOW.timestamp()) + 600}
    token = f"{encode({'alg': 'none', 'typ': 'JWT'})}.{encode(payload)}."
    assert reason(at(), token) == "unsupported algorithm"
    assert reason(at(), signed({"alg": "HS512"}, payload)) == "unsupported algorithm"


@pytest.mark.parametrize(
    "token",
    ["not-a-token", "a.b", "a.b.c.d", "!!!.???.***", "", None, f"{encode([])}.{encode({})}.x"],
)
def test_malformed_tokens_are_refused(token):
    assert reason(at(), token) == "malformed"


def test_signed_tokens_without_sub_or_exp_are_malformed():
    for payload in ({"sub": "ada"}, {"exp": int(NOW.timestamp()) + 60}, [], b"not json"):
        assert reason(at(), signed({"alg": "HS256"}, payload)) == "malformed", payload
