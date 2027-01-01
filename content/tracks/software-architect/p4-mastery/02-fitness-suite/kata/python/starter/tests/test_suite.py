from pathlib import Path

from fitness.ratchet import ratchet
from fitness.suite import violations
from grading_graph import abstract_modules, scan


def test_the_app_adds_no_new_violations():
    text = Path(__file__).parent.parent.joinpath("fitness-baseline.txt").read_text()
    baseline = {line.strip() for line in text.splitlines() if line.strip()}
    result = ratchet(baseline, set(violations(scan("app"), abstract_modules("app"))))
    assert result.passes, f"new violations: {result.new_violations}"
    assert result.fixed == [], "remove these from the baseline"
