"""An assistant you can afford to run: routing, a latency budget, untrusted output and alerts. See README.md."""

from dataclasses import dataclass

# Dollars per million tokens: (input, output).
PRICES = {"small": (1.0, 5.0), "large": (5.0, 25.0)}
LONG_REQUEST = 2000


@dataclass(frozen=True)
class Reply:
    text: str
    input_tokens: int
    output_tokens: int


@dataclass(frozen=True)
class Outcome:
    text: str
    route: str
    escalated: bool
    cost: float


def cost(model, reply):
    raise NotImplementedError("todo: write cost")


def route(text, classifier):
    raise NotImplementedError("todo: write route")


def answer(text, models, classifier, validate):
    raise NotImplementedError("todo: write answer")


def compare(texts, models, classifier, validate):
    raise NotImplementedError("todo: write compare")
