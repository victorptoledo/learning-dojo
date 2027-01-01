"""The configuration of the service, read once from the environment."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import timedelta
from ipaddress import IPv4Network


@dataclass(frozen=True, slots=True)
class Settings:
    # TODO: str() and repr() must not show the database password.
    port: int
    database_url: str
    log_level: str
    trusted_proxies: tuple[IPv4Network, ...]
    shutdown_grace: timedelta

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> Settings:
        """The settings, or one ConfigError with every problem."""
        raise NotImplementedError("todo read and check every variable")
