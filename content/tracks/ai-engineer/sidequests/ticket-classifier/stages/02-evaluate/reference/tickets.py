"""Classifies support tickets with a model and evaluates it offline."""

import html
import json
from collections.abc import Callable
from pathlib import Path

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


class DatasetError(Exception):
    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


def load_dataset(path: str | Path) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    problems: list[str] = []
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            problems.append(f"line {number}: not JSON")
            continue
        if not isinstance(item, dict) or not isinstance(item.get("text"), str) or not isinstance(item.get("label"), str):
            problems.append(f'line {number}: needs "text" and "label"')
        elif item["label"] not in LABELS:
            problems.append(f"line {number}: unknown label '{item['label']}'")
        else:
            rows.append((item["text"], item["label"]))
    if not problems and not rows:
        problems.append("the dataset is empty")
    if problems:
        raise DatasetError(problems)
    return rows


def ratio(part: int, whole: int) -> float:
    return round(part / whole, 3) if whole else 0.0


def evaluate(dataset: list[tuple[str, str]], classifier: Classifier) -> dict:
    predicted_labels = (*LABELS, FALLBACK)
    confusion = {label: {other: 0 for other in predicted_labels} for label in LABELS}
    for text, expected in dataset:
        confusion[expected][classifier.classify(text)] += 1
    total = len(dataset)
    correct = sum(confusion[label][label] for label in LABELS)
    labels = {}
    for label in LABELS:
        hits = confusion[label][label]
        support = sum(confusion[label].values())
        predicted = sum(confusion[other][label] for other in LABELS)
        precision, recall = ratio(hits, predicted), ratio(hits, support)
        f1 = round(2 * precision * recall / (precision + recall), 3) if precision + recall else 0.0
        labels[label] = {"precision": precision, "recall": recall, "f1": f1, "support": support}
    return {
        "total": total,
        "accuracy": ratio(correct, total),
        "needs_human": ratio(sum(confusion[label][FALLBACK] for label in LABELS), total),
        "labels": labels,
        "confusion": confusion,
    }
