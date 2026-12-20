"""Stage 3 contract: the flags command."""

import json

import pytest

from flagship.cli import main
from flagship.rules import bucket

FLAGS = """
[flags.new-checkout]
variants = { on = true, off = false }
default = "off"
rollout = { on = 25, off = 75 }

[[flags.new-checkout.rules]]
attribute = "country"
op = "in"
value = ["BR", "PT"]
variant = "on"

[[flags.new-checkout.rules]]
attribute = "age"
op = "at_least"
value = 65
variant = "on"

[flags.banner]
variants = { short = "Hi", long = "Hello there" }
default = "short"
"""


@pytest.fixture
def flags_file(tmp_path):
    path = tmp_path / "flags.toml"
    path.write_text(FLAGS, encoding="utf-8")
    return path


def run(capsys, *argv):
    code = main([str(arg) for arg in argv])
    out, err = capsys.readouterr()
    return code, out, err


def test_check_a_good_file(capsys, flags_file):
    assert run(capsys, "check", flags_file) == (0, "ok: 2 flags\n", "")


def test_check_counts_one_flag_in_the_singular(capsys, tmp_path):
    path = tmp_path / "one.toml"
    path.write_text('[flags.a]\nvariants = { x = 1 }\ndefault = "x"\n', encoding="utf-8")
    assert run(capsys, "check", path) == (0, "ok: 1 flag\n", "")


def test_check_lists_every_problem_on_stderr(capsys, tmp_path):
    path = tmp_path / "bad.toml"
    path.write_text('[flags.a]\nvariants = { x = 1 }\ndefault = "y"\nenabled = 1\n',
                    encoding="utf-8")
    code, out, err = run(capsys, "check", path)
    assert (code, out) == (1, "")
    assert err.splitlines() == [
        f"{path}: flags.a.enabled: must be true or false",
        f"{path}: flags.a.default: unknown variant 'y'",
    ]


def test_a_file_that_cannot_be_read_is_exit_2(capsys, tmp_path):
    code, out, err = run(capsys, "check", tmp_path / "missing.toml")
    assert (code, out) == (2, "")
    assert err == f"error: cannot read {tmp_path / 'missing.toml'}\n"
    binary = tmp_path / "binary.toml"
    binary.write_bytes(b"\xff\xfe\x00")
    assert run(capsys, "check", binary)[0] == 2


def test_eval_prints_the_variant_and_the_reason(capsys, flags_file):
    assert run(capsys, "eval", flags_file, "new-checkout", "--attr", "country=PT") == (
        0, "on (rule 1)\n", "")
    assert run(capsys, "eval", flags_file, "new-checkout", "--attr", "age=70") == (
        0, "on (rule 2)\n", "")
    assert run(capsys, "eval", flags_file, "new-checkout", "--attr", "age=x70") == (
        0, "off (default)\n", "")
    assert run(capsys, "eval", flags_file, "banner") == (0, "short (default)\n", "")


def test_eval_uses_the_user_for_rollouts(capsys, flags_file):
    expected = "on" if bucket("new-checkout", "alice") < 2500 else "off"
    assert run(capsys, "eval", flags_file, "new-checkout", "--user", "alice") == (
        0, f"{expected} (rollout)\n", "")
    assert run(capsys, "eval", flags_file, "new-checkout", "--user", "123")[1].endswith(
        "(rollout)\n")


def test_eval_as_json(capsys, flags_file):
    code, out, err = run(capsys, "eval", flags_file, "new-checkout", "--attr", "country=BR",
                         "--attr", "age=3", "--json")
    assert (code, err) == (0, "")
    assert json.loads(out) == {"key": "new-checkout", "variant": "on", "value": True,
                               "reason": "rule 1"}


def test_eval_errors(capsys, flags_file, tmp_path):
    code, out, err = run(capsys, "eval", flags_file, "nope")
    assert (code, out, err) == (2, "", "error: no flag 'nope'\n")
    bad = tmp_path / "bad.toml"
    bad.write_text("[flags.a]\n", encoding="utf-8")
    code, out, err = run(capsys, "eval", bad, "a")
    assert (code, out) == (2, "")
    assert "flags check" in err


def test_usage_errors_are_exit_2_without_raising(capsys, flags_file):
    for argv in ([], ["launch"], ["eval", flags_file], ["eval", flags_file, "banner", "--attr",
                                                        "novalue"]):
        code, out, err = run(capsys, *argv)
        assert code == 2, argv
        assert out == ""
        assert err.startswith("flags: "), err
