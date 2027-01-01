import hashlib
import hmac
import re
from collections.abc import Callable
from datetime import datetime, timedelta

from check import Check
from permission import Permission

MAX_TTL = timedelta(hours=1)
_PREFIX = "/objects/"
_KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,255}")
_NUMBER = re.compile(r"[0-9]+")


class ValetKeys:
    """Issues and checks signed URLs that open one object, for a short time and up to a size."""

    def __init__(self, secret: bytes, now: Callable[[], datetime]) -> None:
        if len(secret) < 32:
            raise ValueError("the secret needs at least 32 bytes")
        self._secret = secret
        self._now = now

    def issue(self, object_key: str, permission: Permission, ttl: timedelta, max_bytes: int) -> str:
        """A signed URL for one object."""
        if not _valid_key(object_key):
            raise ValueError(f"invalid object key: {object_key!r}")
        if not timedelta(0) < ttl <= MAX_TTL:
            raise ValueError(f"ttl must be positive and at most {MAX_TTL}")
        if max_bytes <= 0:
            raise ValueError("max_bytes must be positive")
        exp = str(int((self._now() + ttl).timestamp()))
        sig = self._sign(object_key, permission, exp, str(max_bytes))
        return f"{_PREFIX}{object_key}?perm={permission}&exp={exp}&max={max_bytes}&sig={sig}"

    def verify(self, url: str, needed: Permission, content_length: int) -> Check:
        """The first check that fails, or OK."""
        object_key, _, query = url.removeprefix(_PREFIX).partition("?")
        pairs = [pair.partition("=")[::2] for pair in query.split("&")]
        params = dict(pairs)
        if not (
            url.startswith(_PREFIX)
            and _valid_key(object_key)
            and sorted(name for name, _ in pairs) == ["exp", "max", "perm", "sig"]
            and params["perm"] in {"read", "write"}
            and _NUMBER.fullmatch(params["exp"])
            and _NUMBER.fullmatch(params["max"])
        ):
            return Check.MALFORMED
        expected = self._sign(object_key, params["perm"], params["exp"], params["max"])
        if not hmac.compare_digest(expected.encode(), params["sig"].encode()):
            return Check.BAD_SIGNATURE
        if self._now().timestamp() >= int(params["exp"]):
            return Check.EXPIRED
        if params["perm"] != needed:
            return Check.WRONG_PERMISSION
        if content_length > int(params["max"]):
            return Check.TOO_LARGE
        return Check.OK

    def _sign(self, *fields: str) -> str:
        return hmac.new(self._secret, "\n".join(fields).encode(), hashlib.sha256).hexdigest()


def _valid_key(object_key: str) -> bool:
    return (
        _KEY.fullmatch(object_key) is not None and ".." not in object_key and "//" not in object_key
    )
