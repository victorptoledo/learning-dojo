"""Written for you."""

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ClientInfo:
    """Who really sent a request: the client's address, the scheme it used and the host it asked
    for."""

    ip: str
    scheme: str
    host: str | None


class ConfigError(Exception):
    """Every configuration problem, so one restart fixes them all."""

    def __init__(self, problems: Iterable[str]) -> None:
        self.problems = list(problems)
        super().__init__("; ".join(self.problems))
