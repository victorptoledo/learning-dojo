"""Decides which websites may read our answers."""

from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Policy:
    origins: frozenset[str]
    methods: frozenset[str] = frozenset({"GET"})
    headers: frozenset[str] = frozenset()
    credentials: bool = False
    max_age: int = 600


def answer_headers(method: str, headers: Mapping[str, str], policy: Policy) -> dict[str, str]:
    raise NotImplementedError("todo answer_headers")


def check(policy: Policy) -> list[str]:
    raise NotImplementedError("todo check")
