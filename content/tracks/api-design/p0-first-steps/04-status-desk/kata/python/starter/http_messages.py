"""The requests and responses of the articles API."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum


class Method(StrEnum):
    GET = "GET"
    HEAD = "HEAD"
    OPTIONS = "OPTIONS"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"


@dataclass(frozen=True)
class Request:
    """`token` is the bearer token, `body` the article's title, `if_match` the If-Match header."""

    method: Method
    path: str
    token: str | None = None
    body: str | None = None
    if_match: str | None = None


@dataclass(frozen=True)
class Response:
    """Status, headers and body ("" when there is none)."""

    status: int
    headers: Mapping[str, str] = field(default_factory=dict)
    body: str = ""
