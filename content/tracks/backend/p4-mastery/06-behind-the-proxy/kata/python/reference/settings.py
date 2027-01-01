"""The configuration of the service, read once from the environment."""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import timedelta
from ipaddress import IPv4Network

from forwarding import split_values
from models import ConfigError
from networks import parse_network

LEVELS = ("DEBUG", "INFO", "WARN", "ERROR")


@dataclass(frozen=True, slots=True)
class Settings:
    port: int
    database_url: str
    log_level: str
    trusted_proxies: tuple[IPv4Network, ...]
    shutdown_grace: timedelta

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> Settings:
        """The settings, or one ConfigError with every problem."""
        problems: list[str] = []
        port = _number(env, "PORT", 8080, range(1, 65536), problems)
        database_url = env.get("DATABASE_URL", "").strip()
        if not database_url:
            problems.append("DATABASE_URL is required")
        elif not database_url.startswith(("postgres://", "postgresql://")):
            problems.append("DATABASE_URL must be a postgres:// or postgresql:// URL")
        level = env.get("LOG_LEVEL", "").strip() or "INFO"
        if level.upper() not in LEVELS:
            problems.append(f'LOG_LEVEL must be one of {", ".join(LEVELS)}, got "{level}"')
        proxies = []
        for entry in split_values(env.get("TRUSTED_PROXIES", "")):
            try:
                proxies.append(parse_network(entry))
            except ValueError:
                problems.append(f'TRUSTED_PROXIES has an invalid entry "{entry}"')
        grace = _number(env, "SHUTDOWN_GRACE_SECONDS", 20, range(301), problems)
        if problems:
            raise ConfigError(problems)
        return cls(port, database_url, level.upper(), tuple(proxies), timedelta(seconds=grace))

    def __repr__(self) -> str:
        # [^/]* is greedy: it goes on to the last @ before the path.
        url = re.sub(r"(://[^:/@]*:)[^/]*@", r"\1***@", self.database_url)
        return f"Settings(port={self.port}, database_url={url!r}, ...)"


def _number(
    env: Mapping[str, str], name: str, default: int, allowed: range, problems: list[str]
) -> int:
    text = env.get(name, "").strip()
    if not text:
        return default
    if re.fullmatch(r"[0-9]{1,9}", text) and int(text) in allowed:
        return int(text)
    problems.append(f'{name} must be a number from {allowed[0]} to {allowed[-1]}, got "{text}"')
    return default
