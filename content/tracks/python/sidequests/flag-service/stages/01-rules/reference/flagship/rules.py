"""Flags, rules and their evaluation for one context."""

from __future__ import annotations

import hashlib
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
        if self.attribute not in context:
            return False
        actual = context[self.attribute]
        match self.op:
            case "equals":
                return type(actual) is type(self.value) and actual == self.value
            case "in":
                assert isinstance(self.value, tuple)
                return any(type(actual) is type(item) and actual == item for item in self.value)
            case "starts_with":
                return (
                    isinstance(actual, str)
                    and isinstance(self.value, str)
                    and actual.startswith(self.value)
                )
            case "at_least":
                return (
                    type(actual) is int
                    and type(self.value) is int
                    and actual >= self.value
                )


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
    digest = hashlib.sha256(f"{key}/{user}".encode()).digest()
    return int.from_bytes(digest[:8], "big") % 10_000


def evaluate(flag: Flag, context: Context) -> Decision:
    def decide(variant: str, reason: str) -> Decision:
        return Decision(flag.key, variant, flag.variants[variant], reason)

    if not flag.enabled:
        return decide(flag.off_variant or flag.default, "disabled")
    for number, rule in enumerate(flag.rules, start=1):
        if rule.matches(context):
            return decide(rule.variant, f"rule {number}")
    user = context.get("user")
    if flag.rollout and isinstance(user, str) and user:
        point = bucket(flag.key, user)
        limit = 0
        for variant, percent in flag.rollout:
            limit += percent * 100
            if point < limit:
                return decide(variant, "rollout")
    return decide(flag.default, "default")
