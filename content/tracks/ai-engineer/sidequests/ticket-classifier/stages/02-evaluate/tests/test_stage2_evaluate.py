"""Stage 2 contract: load_dataset and evaluate with accuracy, per-label metrics and confusion."""

import json
from pathlib import Path

import pytest

from tickets import Classifier, DatasetError, evaluate, load_dataset

ROWS = [
    ("I was charged twice", "billing"),
    ("Refund my last invoice", "billing"),
    ("The app crashes on start", "bug"),
    ("Button does nothing", "bug"),
    ("Export gives a blank file", "bug"),
    ("Cannot log in", "account"),
    ("Change my email", "account"),
    ("Do you have a mug?", "other"),
]
# What the fake model answers for each ticket: two mistakes and one non-answer.
ANSWERS = {
    "I was charged twice": "billing",
    "Refund my last invoice": "billing",
    "The app crashes on start": "bug",
    "Button does nothing": "Bug.",
    "Export gives a blank file": "billing",
    "Cannot log in": "account",
    "Change my email": "no idea",
    "Do you have a mug?": "other",
}


class Lookup:
    def __init__(self, answers):
        self.answers = answers
        self.calls = 0

    def __call__(self, prompt: str) -> str:
        self.calls += 1
        for text, answer in self.answers.items():
            if text in prompt:
                return answer
        return "?"


def write_jsonl(path: Path, lines: list[str]) -> Path:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def test_load_dataset_reads_rows_and_skips_blank_lines(tmp_path):
    path = write_jsonl(tmp_path / "d.jsonl", [json.dumps({"text": t, "label": l}) for t, l in ROWS[:2]] + [""])
    assert load_dataset(path) == ROWS[:2]


def test_load_dataset_reports_every_bad_line(tmp_path):
    path = write_jsonl(
        tmp_path / "d.jsonl",
        [
            '{"text": "ok", "label": "bug"}',
            "{not json",
            '{"text": "no label"}',
            '["a", "b"]',
            '{"text": 5, "label": "bug"}',
            '{"text": "x", "label": "sales"}',
        ],
    )
    with pytest.raises(DatasetError) as caught:
        load_dataset(path)
    assert caught.value.problems == [
        "line 2: not JSON",
        'line 3: needs "text" and "label"',
        'line 4: needs "text" and "label"',
        'line 5: needs "text" and "label"',
        "line 6: unknown label 'sales'",
    ]


def test_an_empty_dataset(tmp_path):
    with pytest.raises(DatasetError) as caught:
        load_dataset(write_jsonl(tmp_path / "d.jsonl", ["", "  "]))
    assert caught.value.problems == ["the dataset is empty"]


def report():
    return evaluate(ROWS, Classifier(Lookup(ANSWERS)))


def test_accuracy_and_needs_human():
    r = report()
    assert (r["total"], r["accuracy"], r["needs_human"]) == (8, 0.75, 0.125)


def test_the_confusion_matrix():
    confusion = report()["confusion"]
    assert list(confusion) == ["billing", "bug", "account", "other"]
    assert confusion["bug"] == {"billing": 1, "bug": 2, "account": 0, "other": 0, "needs_human": 0}
    assert confusion["account"] == {"billing": 0, "bug": 0, "account": 1, "other": 0, "needs_human": 1}


def test_per_label_metrics():
    labels = report()["labels"]
    assert list(labels) == ["billing", "bug", "account", "other"]
    assert labels["billing"] == {"precision": 0.667, "recall": 1.0, "f1": 0.8, "support": 2}
    assert labels["bug"] == {"precision": 1.0, "recall": 0.667, "f1": 0.8, "support": 3}
    assert labels["account"] == {"precision": 1.0, "recall": 0.5, "f1": 0.667, "support": 2}
    assert labels["other"] == {"precision": 1.0, "recall": 1.0, "f1": 1.0, "support": 1}


def test_a_label_never_predicted_or_never_present_is_zero():
    rows = [("crash", "bug"), ("crash again", "bug")]
    labels = evaluate(rows, Classifier(Lookup({"crash": "other"})))["labels"]
    assert labels["bug"] == {"precision": 0.0, "recall": 0.0, "f1": 0.0, "support": 2}
    assert labels["billing"] == {"precision": 0.0, "recall": 0.0, "f1": 0.0, "support": 0}
    assert labels["other"]["precision"] == 0.0


def test_duplicate_tickets_call_the_model_once():
    model = Lookup(ANSWERS)
    rows = [("Cannot log in", "account"), ("cannot   LOG in", "account"), ("Cannot log in ", "account")]
    assert evaluate(rows, Classifier(model))["accuracy"] == 1.0
    assert model.calls == 1
