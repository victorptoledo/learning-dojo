"""Prompt templates kept in files. See README.md."""

from pathlib import Path


class TemplateError(Exception):
    """Every problem found, in `.problems`."""

    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


def load(path: str | Path):
    raise NotImplementedError("todo: write load")
