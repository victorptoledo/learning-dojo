"""Classifies support tickets with a model, with one retry and a cache."""

import html
from collections.abc import Callable

LABELS = ("billing", "bug", "account", "other")
FALLBACK = "needs_human"
RETRY_NOTE = "Your answer was not one of the labels. Reply with exactly one of: billing, bug, account, other."

Model = Callable[[str], str]


def prompt_for(ticket: str) -> str:
    return (
        "Classify the support ticket into exactly one label: billing, bug, account or other.\n"
        "Reply with the label only.\n\n"
        f"<ticket>\n{html.escape(ticket.strip(), quote=False)}\n</ticket>"
    )


def parse_label(answer: str) -> str | None:
    lines = answer.strip().splitlines()
    if not lines:
        return None
    text = lines[0].strip().strip("*`\"' ").rstrip(".").strip()
    if text.casefold().startswith("label:"):
        text = text[len("label:"):].strip().strip("*`\"' ").rstrip(".")
    text = text.casefold()
    return text if text in LABELS else None


class Classifier:
    def __init__(self, model: Model):
        self.model = model
        self.calls = 0
        self.cache: dict[str, str] = {}

    def _ask(self, prompt: str) -> str:
        self.calls += 1
        return self.model(prompt)

    def classify(self, ticket: str) -> str:
        if not ticket.strip():
            raise ValueError("the ticket is blank")
        key = " ".join(ticket.split()).casefold()
        if key in self.cache:
            return self.cache[key]
        prompt = prompt_for(ticket)
        try:
            label = parse_label(self._ask(prompt))
            if label is None:
                label = parse_label(self._ask(prompt + "\n\n" + RETRY_NOTE))
        except Exception:
            return FALLBACK
        result = label or FALLBACK
        self.cache[key] = result
        return result
