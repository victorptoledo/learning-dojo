import re
from collections.abc import Collection, Iterable
from dataclasses import dataclass

DAY = 24 * 60 * 60
IP = re.compile(r"\d+(?:\.\d+){3}")


@dataclass(frozen=True)
class Cert:
    subject: str
    issuer: str
    key: str
    signed_by: str
    names: tuple[str, ...] = ()
    not_before: float = 0
    not_after: float = 10**10
    is_ca: bool = False


def matches(pattern: str, host: str) -> bool:
    pattern, host = pattern.lower(), host.lower().removesuffix(".")
    if "*" not in pattern:
        return pattern == host
    first, _, rest = pattern.partition(".")
    own, _, above = host.partition(".")
    if first != "*" or "*" in rest or "." not in rest or IP.fullmatch(host):
        return False
    return bool(own) and above == rest


def _issuer(cert: Cert, candidates: Iterable[Cert]) -> Cert | None:
    return next((c for c in candidates if c.subject == cert.issuer and c.key == cert.signed_by), None)


def _path(chain: list[Cert], trusted: Collection[Cert]) -> tuple[list[Cert], bool]:
    """The certificates from the server up, and whether the end is trusted."""
    path = [chain[0]]
    while path[-1] not in trusted:
        if root := _issuer(path[-1], trusted):
            return [*path, root], True
        above = _issuer(path[-1], (cert for cert in chain if cert not in path))
        if above is None:
            return path, False
        path.append(above)
    return path, True


def check(chain: list[Cert], host: str, now: float, trusted: Collection[Cert]) -> str:
    if not chain:
        return "no certificate"
    server = chain[0]
    if not any(matches(name, host) for name in server.names):
        return "wrong name"
    path, complete = _path(chain, trusted)
    if not complete:
        self_signed = server.subject == server.issuer and server.key == server.signed_by
        return "self-signed" if self_signed else f"unknown issuer: {path[-1].issuer}"
    for cert in path[1:]:
        if not cert.is_ca:
            return f"not a CA: {cert.subject}"
    for cert in path:
        if now > cert.not_after:
            return f"expired: {cert.subject}"
        if now < cert.not_before:
            return f"not valid yet: {cert.subject}"
    return "ok"


def days_left(chain: list[Cert], now: float) -> int:
    if not chain:
        raise ValueError("no certificate")
    return int((min(cert.not_after for cert in chain) - now) // DAY)
