"""Decides which websites may read our answers."""

import re
from collections.abc import Mapping
from dataclasses import dataclass

ORIGIN = re.compile(r"https?://[a-z0-9.-]+(:[0-9]{1,5})?")


@dataclass(frozen=True)
class Policy:
    origins: frozenset[str]
    methods: frozenset[str] = frozenset({"GET"})
    headers: frozenset[str] = frozenset()
    credentials: bool = False
    max_age: int = 600


def _allowed_origin(origin: str | None, policy: Policy) -> str | None:
    if origin is None:
        return None
    if "*" in policy.origins and not policy.credentials:
        return "*"
    return origin if origin in policy.origins - {"*", "null"} else None


def answer_headers(method: str, headers: Mapping[str, str], policy: Policy) -> dict[str, str]:
    asked = {name.lower(): value for name, value in headers.items()}
    answer = {"Vary": "Origin"}
    origin = _allowed_origin(asked.get("origin"), policy)
    if origin is None:
        return answer
    allowed = {"Access-Control-Allow-Origin": origin}
    if policy.credentials:
        allowed["Access-Control-Allow-Credentials"] = "true"
    wanted_method = asked.get("access-control-request-method")
    if method == "OPTIONS" and wanted_method is not None:
        names = asked.get("access-control-request-headers", "").split(",")
        wanted = {name.strip().lower() for name in names} - {""}
        if wanted_method not in policy.methods or not wanted <= policy.headers:
            return answer
        allowed["Access-Control-Allow-Methods"] = ", ".join(sorted(policy.methods))
        if policy.headers:
            allowed["Access-Control-Allow-Headers"] = ", ".join(sorted(policy.headers))
        allowed["Access-Control-Max-Age"] = str(policy.max_age)
    return answer | allowed


def check(policy: Policy) -> list[str]:
    problems = []
    for origin in sorted(policy.origins):
        if origin == "*":
            if policy.credentials:
                problems.append('"*" with credentials')
        elif origin == "null":
            problems.append("null is not an origin")
        elif not ORIGIN.fullmatch(origin):
            problems.append(f"not an origin: {origin}")
    return problems
