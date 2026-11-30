"""Stage 3 contract: gate() against a baseline and the eval command with exit codes."""

import json
from pathlib import Path

from tickets import LABELS, gate, main


def make_report(accuracy, recalls=None, needs_human=0.0):
    recalls = recalls or {}
    return {
        "total": 10,
        "accuracy": accuracy,
        "needs_human": needs_human,
        "labels": {
            label: {"precision": 1.0, "recall": recalls.get(label, 1.0), "f1": 1.0, "support": 2}
            for label in LABELS
        },
        "confusion": {},
    }


def test_no_change_passes():
    assert gate(make_report(0.9), make_report(0.9)) == []


def test_an_accuracy_drop_over_the_limit_fails():
    assert gate(make_report(0.85), make_report(0.9)) == ["accuracy fell from 0.900 to 0.850"]


def test_a_drop_equal_to_the_limit_passes():
    assert gate(make_report(0.88), make_report(0.9)) == []
    assert gate(make_report(0.9, {"bug": 0.75}), make_report(0.9, {"bug": 0.8})) == []


def test_one_label_can_fail_while_the_average_holds():
    report = make_report(0.92, {"bug": 0.7, "other": 0.6})
    baseline = make_report(0.9, {"bug": 0.8, "other": 0.9})
    assert gate(report, baseline) == [
        "recall of 'bug' fell from 0.800 to 0.700",
        "recall of 'other' fell from 0.900 to 0.600",
    ]


def test_more_fallbacks_fail():
    assert gate(make_report(0.9, needs_human=0.1), make_report(0.9)) == ["needs_human rose from 0.000 to 0.100"]


def test_custom_limits():
    assert gate(make_report(0.85), make_report(0.9), max_accuracy_drop=0.1) == []
    assert gate(make_report(0.89), make_report(0.9), max_accuracy_drop=0.0) == ["accuracy fell from 0.900 to 0.890"]


def test_improvements_never_fail():
    assert gate(make_report(1.0, needs_human=0.0), make_report(0.5, {"bug": 0.1}, needs_human=0.4)) == []


DATA = [
    {"text": "charged twice", "label": "billing"},
    {"text": "app crashes", "label": "bug"},
    {"text": "cannot log in", "label": "account"},
    {"text": "mug for sale?", "label": "other"},
]


def model_from(answers):
    def model(prompt: str) -> str:
        for text, answer in answers.items():
            if text in prompt:
                return answer
        return "?"

    return model


GOOD = model_from({"charged": "billing", "crashes": "bug", "log in": "account", "mug": "other"})
WORSE = model_from({"charged": "billing", "crashes": "billing", "log in": "account", "mug": "other"})


def setup_data(tmp_path: Path) -> Path:
    path = tmp_path / "tickets.jsonl"
    path.write_text("".join(json.dumps(row) + "\n" for row in DATA), encoding="utf-8")
    return path


def test_update_baseline_writes_the_report(tmp_path, capsys):
    data = setup_data(tmp_path)
    baseline = tmp_path / "baseline.json"
    assert main(["eval", str(data), "--baseline", str(baseline), "--update-baseline"], GOOD) == 0
    saved = json.loads(baseline.read_text(encoding="utf-8"))
    assert (saved["accuracy"], saved["total"]) == (1.0, 4)
    assert "accuracy 1.000 on 4 tickets, needs_human 0.000" in capsys.readouterr().out


def test_the_same_model_passes_the_gate(tmp_path, capsys):
    data, baseline = setup_data(tmp_path), tmp_path / "baseline.json"
    main(["eval", str(data), "--baseline", str(baseline), "--update-baseline"], GOOD)
    assert main(["eval", str(data), "--baseline", str(baseline)], GOOD) == 0


def test_a_worse_model_fails_with_each_regression(tmp_path, capsys):
    data, baseline = setup_data(tmp_path), tmp_path / "baseline.json"
    main(["eval", str(data), "--baseline", str(baseline), "--update-baseline"], GOOD)
    capsys.readouterr()
    assert main(["eval", str(data), "--baseline", str(baseline)], WORSE) == 1
    err = capsys.readouterr().err
    assert "regression: accuracy fell from 1.000 to 0.750" in err
    assert "regression: recall of 'bug' fell from 1.000 to 0.000" in err


def test_no_baseline_is_exit_2(tmp_path, capsys):
    data = setup_data(tmp_path)
    assert main(["eval", str(data), "--baseline", str(tmp_path / "none.json")], GOOD) == 2
    assert "no baseline" in capsys.readouterr().err


def test_a_bad_dataset_is_exit_2(tmp_path, capsys):
    data = tmp_path / "bad.jsonl"
    data.write_text('{"text": "x", "label": "sales"}\n', encoding="utf-8")
    assert main(["eval", str(data), "--baseline", str(tmp_path / "b.json"), "--update-baseline"], GOOD) == 2
    assert "error: line 1: unknown label 'sales'" in capsys.readouterr().err


def test_bad_arguments_are_exit_2(tmp_path, capsys):
    data = setup_data(tmp_path)
    for argv in ([], ["eval", str(data)], ["eval", str(data), "--base", "b.json"], ["eval", str(tmp_path / "no.jsonl"), "--baseline", "b.json"]):
        assert main(argv, GOOD) == 2
