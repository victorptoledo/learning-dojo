"""Flags read from TOML, with every problem reported at once."""

from __future__ import annotations

import re
import tomllib
from typing import Any, cast

from flagship.rules import Flag, Op, Rule, Scalar

KEY = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
FLAG_FIELDS = {"enabled", "variants", "default", "off_variant", "rollout", "rules"}
RULE_FIELDS = {"attribute", "op", "value", "variant"}
OPS: tuple[Op, ...] = ("equals", "in", "starts_with", "at_least")


class ConfigError(Exception):
    """A configuration with problems; ``problems`` lists them all, in document order."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__("\n".join(problems))
        self.problems = problems


def _scalar(value: object) -> bool:
    return isinstance(value, (str, int, bool))


def load_flags(text: str) -> dict[str, Flag]:
    try:
        document = tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        raise ConfigError([f"toml: {error}"]) from error
    problems: list[str] = []
    flags: dict[str, Flag] = {}
    for name in document:
        if name != "flags":
            problems.append(f"{name}: unknown table")
    table = document.get("flags", {})
    if not isinstance(table, dict):
        raise ConfigError(["flags: must be a table"])
    for key, raw in table.items():
        path = f"flags.{key}"
        if not KEY.fullmatch(key):
            problems.append(f"{path}: bad key")
            continue
        if not isinstance(raw, dict):
            problems.append(f"{path}: must be a table")
            continue
        flag = _flag(key, path, cast(dict[str, Any], raw), problems)
        if flag is not None:
            flags[key] = flag
    if problems:
        raise ConfigError(problems)
    return flags


def _flag(key: str, path: str, raw: dict[str, Any], problems: list[str]) -> Flag | None:
    before = len(problems)
    for name in raw:
        if name not in FLAG_FIELDS:
            problems.append(f"{path}.{name}: unknown field")
    variants = raw.get("variants")
    if not isinstance(variants, dict) or not variants:
        problems.append(f"{path}.variants: must be a table with at least one variant")
        variants = {}
    enabled = raw.get("enabled", True)
    if not isinstance(enabled, bool):
        problems.append(f"{path}.enabled: must be true or false")

    def variant(field: str, value: object) -> str:
        if not isinstance(value, str) or (variants and value not in variants):
            problems.append(f"{field}: unknown variant {value!r}")
            return ""
        return value

    default = variant(f"{path}.default", raw.get("default"))
    off_variant = None
    if "off_variant" in raw:
        off_variant = variant(f"{path}.off_variant", raw["off_variant"])

    rules: list[Rule] = []
    raw_rules = raw.get("rules", [])
    if not isinstance(raw_rules, list):
        problems.append(f"{path}.rules: must be an array of tables")
        raw_rules = []
    for index, raw_rule in enumerate(raw_rules):
        rule = _rule(f"{path}.rules[{index}]", raw_rule, variant, problems)
        if rule is not None:
            rules.append(rule)

    rollout: list[tuple[str, int]] = []
    raw_rollout = raw.get("rollout", {})
    if not isinstance(raw_rollout, dict):
        problems.append(f"{path}.rollout: must be a table")
        raw_rollout = {}
    for name, percent in raw_rollout.items():
        if name not in variants:
            problems.append(f"{path}.rollout.{name}: unknown variant {name!r}")
        elif type(percent) is not int or not 0 <= percent <= 100:
            problems.append(f"{path}.rollout.{name}: must be a whole number from 0 to 100")
        else:
            rollout.append((name, percent))
    if raw_rollout and len(rollout) == len(raw_rollout) and sum(p for _, p in rollout) != 100:
        problems.append(f"{path}.rollout: percentages must add up to 100")

    if len(problems) > before:
        return None
    return Flag(
        key=key,
        variants=dict(variants),
        default=default,
        enabled=enabled,
        off_variant=off_variant,
        rules=tuple(rules),
        rollout=tuple(rollout),
    )


def _rule(path: str, raw: object, variant: Any, problems: list[str]) -> Rule | None:
    if not isinstance(raw, dict):
        problems.append(f"{path}: must be a table")
        return None
    before = len(problems)
    for name in raw:
        if name not in RULE_FIELDS:
            problems.append(f"{path}.{name}: unknown field")
    attribute = raw.get("attribute")
    if not isinstance(attribute, str) or not attribute:
        problems.append(f"{path}.attribute: must be a non-empty string")
    op = raw.get("op")
    value = raw.get("value")
    if op not in OPS:
        problems.append(f"{path}.op: must be one of {', '.join(OPS)}")
    elif op == "in":
        if not isinstance(value, list) or not value or not all(_scalar(v) for v in value):
            problems.append(f"{path}.value: must be a non-empty array of strings or numbers")
    elif op == "at_least":
        if type(value) is not int:
            problems.append(f"{path}.value: must be a whole number")
    elif op == "starts_with":
        if not isinstance(value, str):
            problems.append(f"{path}.value: must be a string")
    elif not _scalar(value):
        problems.append(f"{path}.value: must be a string, number or boolean")
    target = variant(f"{path}.variant", raw.get("variant"))
    if len(problems) > before:
        return None
    stored: Scalar | tuple[Scalar, ...] = tuple(value) if isinstance(value, list) else value
    return Rule(cast(str, attribute), cast(Op, op), stored, target)
