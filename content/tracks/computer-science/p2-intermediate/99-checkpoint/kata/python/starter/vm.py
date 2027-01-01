"""Runs stack-machine bytecode."""

from collections.abc import Sequence

from bytecode import Instr


def run(code: Sequence[Instr], max_steps: int = 100_000_000) -> list[int]:
    """The values that the program prints."""
    raise NotImplementedError("todo write run()")
