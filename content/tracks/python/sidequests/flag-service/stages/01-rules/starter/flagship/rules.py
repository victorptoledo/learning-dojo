"""Flags, rules and their evaluation for one context. See README.md."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

type Scalar = str | int | bool
type Context = dict[str, Scalar]
type Op = Literal["equals", "in", "starts_with", "at_least"]


@dataclass(frozen=True, slots=True)
class Rule:
    attribute: str
    op: Op
    value: Scalar | tuple[Scalar, ...]
    variant: str

    def matches(self, context: Context) -> bool:
        raise NotImplementedError("todo: matches")


@dataclass(frozen=True, slots=True)
class Flag:
    key: str
    variants: dict[str, object]
    default: str
    enabled: bool = True
    off_variant: str | None = None
    rules: tuple[Rule, ...] = ()
    rollout: tuple[tuple[str, int], ...] = field(default=())


@dataclass(frozen=True, slots=True)
class Decision:
    key: str
    variant: str
    value: object
    reason: str


def bucket(key: str, user: str) -> int:
    """A stable number from 0 to 9999 for this flag and user."""
    raise NotImplementedError("todo: bucket")


def evaluate(flag: Flag, context: Context) -> Decision:
    raise NotImplementedError("todo: evaluate")
