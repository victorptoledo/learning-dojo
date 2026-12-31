from pathlib import Path

from dojo_aws import guard

FIXTURES = Path(__file__).parent / "fixtures"


def broken_rules(fixture):
    return sorted({failure.split(":")[0] for failure in guard("house.guard", FIXTURES / fixture)})


def test_the_good_template_passes():
    assert broken_rules("good.yaml") == []


def test_the_bad_template_breaks_both_rules():
    assert broken_rules("bad.yaml") == ["logs_expire", "queues_are_encrypted"]
