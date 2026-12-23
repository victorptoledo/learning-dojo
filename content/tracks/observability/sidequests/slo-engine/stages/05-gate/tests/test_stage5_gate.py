import json
import subprocess
import sys
from pathlib import Path

import pytest
import slo

PROGRAM = Path(slo.__file__)
DAY = 1440
SPEC = """
[[slo]]
name = "search"
service = "web | mobile"
owner = "team-web"
objective = 99
window_days = 7

[[slo]]
name = "checkout"
service = "shop"
owner = "team-payments"
objective = 99.0
window_days = 7
"""


@pytest.fixture
def run(tmp_path):
    (tmp_path / "slo.toml").write_text(SPEC)

    def run(*arguments):
        command = [sys.executable, str(PROGRAM), *map(str, arguments)]
        return subprocess.run(command, cwd=tmp_path, capture_output=True, text=True, timeout=60)

    return run


def write(folder, name, *parts):
    """A CSV file from (slo, first, last, good, total), one row per minute."""
    lines = ["slo,minute,good,total"]
    for objective, first, last, good, total in parts:
        lines += [f"{objective},{minute},{good},{total}" for minute in range(first + 1, last + 1)]
    (folder / name).write_text("\n".join(lines) + "\n")
    return name


def test_stage5_ingest_and_gate(run, tmp_path):
    result = run("ingest", write(tmp_path, "a.csv", ("checkout", 0, 7 * DAY, 998, 1000)))
    assert (result.returncode, result.stdout.strip()) == (0, f"{7 * DAY} rows")
    result = run("gate", "checkout")
    assert (result.returncode, result.stdout.strip()) == (0, "checkout: ship, 80.0% of the budget left")
    assert run("gate", "search").returncode == 2


def test_stage5_a_freeze_and_its_override(run, tmp_path):
    run("ingest", write(tmp_path, "a.csv", ("checkout", 0, 7 * DAY, 970, 1000)))
    result = run("gate", "checkout")
    assert (result.returncode, result.stdout.strip()) == (1, "checkout: freeze, -200.0% of the budget left")
    result = run("gate", "checkout", "--override", "security fix")
    assert result.returncode == 0
    assert result.stderr.strip() == "gate: overridden: security fix"
    assert run("gate", "checkout", "--override", " ").returncode == 2
    assert run("gate", "search", "--override", "security fix").returncode == 2


def test_stage5_alerts(run, tmp_path):
    files = [
        write(tmp_path, "a.csv", ("checkout", 0, 3 * DAY, 1000, 1000)),
        write(tmp_path, "b.csv", ("checkout", 3 * DAY - 60, 3 * DAY, 900, 1000)),
    ]
    assert run("ingest", *files).returncode == 0
    result = run("alerts")
    found = [json.loads(line) for line in result.stdout.splitlines()]
    assert result.returncode == 1
    assert found[0]["slo"] == "checkout"
    assert (found[0]["window"], found[0]["burn_rate"], found[0]["limit"]) == (60, 10.0, 3.36)
    before = run("alerts", "--now", 3 * DAY - 60)
    assert (before.returncode, before.stdout) == (0, "")


def test_stage5_exclude(run, tmp_path):
    run("ingest", write(tmp_path, "a.csv", ("checkout", 0, 100, 0, 10), ("checkout", 100, 200, 10, 10)))
    assert run("gate", "checkout").returncode == 1
    result = run("exclude", "checkout", 0, 100, "--by", "ana", "--reason", "agreed maintenance")
    assert (result.returncode, result.stdout.strip()) == (0, "exclusion 1")
    assert run("gate", "checkout").returncode == 0
    for wrong in (["nobody", 0, 10, "ana"], ["checkout", 10, 10, "ana"], ["checkout", 0, 10, " "]):
        assert run("exclude", *wrong[:3], "--by", wrong[3], "--reason", "x").returncode == 2


def test_stage5_report(run, tmp_path):
    run("ingest", write(tmp_path, "a.csv", ("checkout", 0, 7 * DAY, 970, 1000)))
    header = [
        "# Service level objectives",
        "",
        "| SLO | Service | Objective | Measured | Budget left | Runs out in | Decision |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    result = run("report")
    assert result.returncode == 0
    assert result.stdout.splitlines() == [
        *header,
        "| checkout | shop | 99.0% | 97.00% | -200.0% | 0.0 days | freeze |",
        r"| search | web \| mobile | 99% | - | - | - | no data |",
    ]
    run("ingest", write(tmp_path, "b.csv", ("search", 0, 7 * DAY, 100, 100)))
    run("exclude", "search", 100, 140, "--by", "ana", "--reason", "moved | twice\nat night")
    lines = run("report").stdout.splitlines()
    assert lines[5] == r"| search | web \| mobile | 99% | 100.00% | 100.0% | - | ship |"
    assert lines[6:] == [
        "",
        "## Excluded time",
        "",
        r"- search: 40 minutes, by ana: moved \| twice at night",
    ]


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        ("slo,minute,good,total\ncheckout,1,1,1\nchekout,2,1,1\n", "bad.csv:3: unknown slo chekout"),
        ("slo,minute,good,total\ncheckout,one,1,1\n", "bad.csv:2: "),
        ("slo,minute,good,total\ncheckout,1,1\n", "bad.csv:2: "),
        ("minute,good\n1,1\n", "bad.csv"),
        ("slo,minute,good,total\ncheckout,1,2,1\n", ""),
    ],
)
def test_stage5_a_bad_file_changes_nothing(run, tmp_path, text, problem):
    good = write(tmp_path, "good.csv", ("checkout", 0, 5, 1, 1))
    (tmp_path / "bad.csv").write_text(text)
    result = run("ingest", good, "bad.csv")
    assert result.returncode == 2
    assert problem in result.stderr
    assert "Traceback" not in result.stderr
    assert run("gate", "checkout").returncode == 2


def test_stage5_a_bad_specification_has_one_line_per_problem(run, tmp_path):
    (tmp_path / "slo.toml").write_text('[[slo]]\nname = "x"\nservice = "s"\nobjective = 100\n')
    result = run("report")
    assert result.returncode == 2
    assert result.stderr.splitlines() == [
        "slo: x: owner is missing",
        "slo: x: objective must be a percentage between 0 and 100, both excluded",
    ]


def test_stage5_other_mistakes(run):
    for arguments in (["--spec", "none.toml", "report"], ["gate", "nobody"], ["ingest", "none.csv"], ["dance"]):
        result = run(*arguments)
        assert result.returncode == 2
        assert result.stderr.strip()
        assert "Traceback" not in result.stderr
