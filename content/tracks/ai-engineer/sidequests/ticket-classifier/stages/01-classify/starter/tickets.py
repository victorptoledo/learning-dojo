"""Classifies support tickets with a model. See README.md."""

from collections.abc import Callable

LABELS = ("billing", "bug", "account", "other")
FALLBACK = "needs_human"

Model = Callable[[str], str]


def prompt_for(ticket: str) -> str:
    raise NotImplementedError("todo: write prompt_for")


def parse_label(answer: str) -> str | None:
    raise NotImplementedError("todo: write parse_label")


class Classifier:
    def __init__(self, model: Model):
        self.model = model
        self.calls = 0

    def classify(self, ticket: str) -> str:
        raise NotImplementedError("todo: write classify")
