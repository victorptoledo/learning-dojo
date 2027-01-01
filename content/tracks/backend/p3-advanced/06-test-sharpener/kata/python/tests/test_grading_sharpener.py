"""Runs your tests against the real rules and against each mutant."""

import os
import shutil
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree

import pytest

TESTS = Path(__file__).parent
KATA = TESTS.parent


@pytest.fixture
def run_your_tests(tmp_path):
    """Runs them in a folder of their own, with `pricing` replaced. Returns (tests, failures)."""

    def run(pricing: Path, bug: str = "") -> tuple[int, int]:
        shutil.copy(KATA / "cart.py", tmp_path)
        shutil.copy(pricing, tmp_path / "pricing.py")
        shutil.copy(TESTS / "test_pricing.py", tmp_path)
        command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
        done = subprocess.run(
            [*command, "--junitxml=report.xml", "test_pricing.py"],
            cwd=tmp_path,
            env={**os.environ, "PRICING_BUG": bug},
            capture_output=True,
            text=True,
            timeout=60,
        )
        report = tmp_path / "report.xml"
        assert report.exists(), f"your tests did not run:\n{done.stdout[-2000:]}"
        suite = ElementTree.parse(report).getroot().find("testsuite")
        return int(suite.get("tests")), int(suite.get("failures")) + int(suite.get("errors"))

    return run


def test_your_tests_pass_against_the_real_rules(run_your_tests):
    tests, failures = run_your_tests(KATA / "pricing.py")
    assert tests > 0, "your tests did not run"
    assert failures == 0, "a test fails against the correct implementation"


def test_you_wrote_at_least_six_tests(run_your_tests):
    tests, _ = run_your_tests(KATA / "pricing.py")
    assert tests >= 6


@pytest.mark.parametrize(
    ("bug", "hint"),
    [
        ("bulk-boundary", "exactly 10 units"),
        ("unit-rounding", "a bulk line whose unit price is not a multiple of 10"),
        ("quantity-zero", "a line with 0 units"),
        ("quantity-101", "a line with 101 units"),
        ("empty-cart", "no lines at all"),
        ("coupon-boundary", "a subtotal of exactly 5 000 with SAVE5"),
        ("unknown-coupon", "a coupon that does not exist"),
        ("gold-before-coupon", "a GOLD order just above 5 000 with SAVE5"),
        ("gold-rounding", "a GOLD amount whose 95 % ends in .5 or more"),
        ("shipping-boundary", "an amount of exactly 3 000"),
    ],
)
def test_kills_the_mutant(run_your_tests, bug, hint):
    _, failures = run_your_tests(TESTS / "mutant_pricing.py", bug)
    assert failures > 0, f"mutant '{bug}' survived: no test failed. Hint: {hint}"
