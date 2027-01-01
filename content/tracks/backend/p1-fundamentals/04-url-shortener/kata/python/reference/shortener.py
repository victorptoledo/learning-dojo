"""The rules of short links, with the links in memory."""

import re
import secrets
import string
import threading
from urllib.parse import urlsplit

from links import CodeTaken, InvalidCode, InvalidUrl, Link, LinkNotFound

ALPHABET = string.ascii_letters + string.digits


class Shortener:
    def __init__(self) -> None:
        self._links: dict[str, Link] = {}
        self._lock = threading.Lock()

    def create(self, url: str | None, code: str | None = None) -> Link:
        """Stores a new link, with a random code when none is given."""
        target = _valid_url(url)
        with self._lock:
            code = self._free_code() if code is None else code.strip()
            if not re.fullmatch(r"[A-Za-z0-9-]{3,20}", code):
                raise InvalidCode(code)
            if code in self._links:
                raise CodeTaken(code)
            link = self._links[code] = Link(code=code, url=target)
            return link

    def follow(self, code: str) -> str:
        """Counts one click and returns the target url."""
        with self._lock:
            link = self.find(code)
            self._links[code] = link.model_copy(update={"clicks": link.clicks + 1})
            return link.url

    def find(self, code: str) -> Link:
        link = self._links.get(code)
        if link is None:
            raise LinkNotFound(code)
        return link

    def top(self, limit: int) -> list[Link]:
        """The most clicked links first; ties by code."""
        with self._lock:
            links = list(self._links.values())
        return sorted(links, key=lambda link: (-link.clicks, link.code))[:limit]

    def _free_code(self) -> str:
        while True:
            code = "".join(secrets.choice(ALPHABET) for _ in range(7))
            if code not in self._links:
                return code


def _valid_url(url: str | None) -> str:
    text = (url or "").strip()
    try:
        parts = urlsplit(text)
    except ValueError:
        raise InvalidUrl(url) from None
    if parts.scheme not in ("http", "https") or not parts.hostname or re.search(r"\s", text):
        raise InvalidUrl(url)
    return text
