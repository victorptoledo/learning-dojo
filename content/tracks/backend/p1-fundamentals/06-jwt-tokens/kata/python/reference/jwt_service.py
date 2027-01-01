"""Issues and verifies HS256 JSON Web Tokens."""

import base64
import hmac
import json
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta
from typing import Any

from claims import Claims, InvalidToken


class JwtService:
    def __init__(self, secret: bytes, now: Callable[[], datetime]) -> None:
        self._secret = secret
        self._now = now

    def issue(self, subject: str, roles: Sequence[str], lifetime: timedelta) -> str:
        expires_at = int((self._now() + lifetime).timestamp())
        header = {"alg": "HS256", "typ": "JWT"}
        payload = {"sub": subject, "exp": expires_at, "roles": list(roles)}
        signed = f"{_encode_json(header)}.{_encode_json(payload)}"
        return f"{signed}.{_encode(self._sign(signed))}"

    def verify(self, token: str | None) -> Claims:
        match (token or "").split("."):
            case [header, payload, signature]:
                pass
            case _:
                raise InvalidToken("malformed")
        if _decode_json(header).get("alg") != "HS256":
            raise InvalidToken("unsupported algorithm")
        if not hmac.compare_digest(self._sign(f"{header}.{payload}"), _decode(signature)):
            raise InvalidToken("bad signature")
        claims = _decode_json(payload)
        subject, expires, roles = claims.get("sub"), claims.get("exp"), claims.get("roles", [])
        if not isinstance(subject, str) or not isinstance(expires, int):
            raise InvalidToken("malformed")
        expires_at = datetime.fromtimestamp(expires, UTC)
        if self._now() >= expires_at:
            raise InvalidToken("expired")
        return Claims(subject, expires_at, tuple(roles))

    def _sign(self, text: str) -> bytes:
        return hmac.digest(self._secret, text.encode(), "sha256")


def _encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data, padded=False).decode()


def _encode_json(value: dict[str, Any]) -> str:
    return _encode(json.dumps(value, separators=(",", ":")).encode())


def _decode(part: str) -> bytes:
    try:
        return base64.b64decode(part, altchars=b"-_", validate=True, padded=False)
    except ValueError:
        raise InvalidToken("malformed") from None


def _decode_json(part: str) -> dict[str, Any]:
    try:
        value = json.loads(_decode(part))
    except ValueError:
        raise InvalidToken("malformed") from None
    if not isinstance(value, dict):
        raise InvalidToken("malformed")
    return value
