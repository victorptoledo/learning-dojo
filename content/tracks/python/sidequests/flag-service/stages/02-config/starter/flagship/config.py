"""Flags read from TOML, with every problem reported at once. See README.md."""

from __future__ import annotations

from flagship.rules import Flag


class ConfigError(Exception):
    """A configuration with problems; ``problems`` lists them all, in order."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__("\n".join(problems))
        self.problems = problems


def load_flags(text: str) -> dict[str, Flag]:
    raise NotImplementedError("todo: load_flags")
