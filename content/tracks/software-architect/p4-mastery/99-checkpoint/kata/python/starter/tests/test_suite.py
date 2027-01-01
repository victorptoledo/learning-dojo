"""The ratchet: the build fails on a new violation and asks you to drop the fixed ones."""

from pathlib import Path

from fitness.architecture_rules import violations
from grading_graph import scan


def baseline() -> set[str]:
    text = Path(__file__).parent.parent.joinpath("fitness-baseline.txt").read_text()
    return {line.strip() for line in text.splitlines() if line.strip()}


def test_no_new_violations():
    added = set(violations(scan("shop"))) - baseline()
    assert added == set(), "new violations: fix them, do not add them to the baseline"


def test_the_baseline_has_no_fixed_violations():
    fixed = baseline() - set(violations(scan("shop")))
    assert fixed == set(), "fixed violations: remove them, so they cannot come back"
