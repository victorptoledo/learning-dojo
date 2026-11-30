"""Combinational circuits from a text netlist. See README.md."""


class CircuitError(Exception):
    """Every problem found, in `.problems`."""

    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


def parse(text: str):
    raise NotImplementedError("todo: write parse")
