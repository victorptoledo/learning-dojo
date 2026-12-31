"""Finds deadlocks: those of this moment, and those that could happen."""


def deadlocked(holds: dict[str, str], waits: dict[str, str]) -> list[str]:
    raise NotImplementedError("todo deadlocked")


def risky(programs: list[list[str]]) -> bool:
    raise NotImplementedError("todo risky")


def safe_order(programs: list[list[str]]) -> list[str]:
    raise NotImplementedError("todo safe_order")
