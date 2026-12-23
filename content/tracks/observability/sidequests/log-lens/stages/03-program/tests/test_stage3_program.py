import gzip
import json
import subprocess
import sys
from pathlib import Path

import loglens
import pytest

PROGRAM = Path(loglens.__file__)
FIRST = [
    {"ts": "2026-12-01T10:00:00Z", "level": "info", "msg": "started", "route": "/pay", "ms": 10},
    {"ts": "2026-12-01T10:00:01Z", "level": "error", "msg": "Payment failed", "route": "/pay", "ms": 300},
]
SECOND = [
    {"level": "warn", "msg": "slow", "route": "/cart", "http": {"status": 200}, "cached": True},
    {"ts": "2026-12-01T10:00:03Z", "msg": "no level", "route": "/cart", "ms": 7},
]


def lens(*arguments, stdin=""):
    command = [sys.executable, str(PROGRAM), *map(str, arguments)]
    return subprocess.run(command, input=stdin, capture_output=True, text=True, timeout=30)


def write(records):
    return "".join(json.dumps(record) + "\n" for record in records)


@pytest.fixture
def logs(tmp_path):
    plain, packed = tmp_path / "app.log", tmp_path / "app.log.1.gz"
    plain.write_text(write(FIRST) + "\nTraceback (most recent call last):\n[]\n")
    packed.write_bytes(gzip.compress(write(SECOND).encode()))
    return [plain, packed]


def test_stage3_prints_records_for_people(logs):
    result = lens("", *logs)
    assert result.returncode == 0
    assert result.stdout.splitlines() == [
        "2026-12-01T10:00:00Z INFO  started route=/pay ms=10",
        "2026-12-01T10:00:01Z ERROR Payment failed route=/pay ms=300",
        '- WARN  slow route=/cart http={"status": 200} cached=true',
        "2026-12-01T10:00:03Z -     no level route=/cart ms=7",
    ]
    assert result.stderr.strip() == "loglens: skipped 2 lines that are not records"


def test_stage3_json_keeps_the_records(logs):
    result = lens("level>=warn", *logs, "--json")
    assert [json.loads(line) for line in result.stdout.splitlines()] == [FIRST[1], SECOND[0]]


def test_stage3_reads_standard_input():
    for files in ([], ["-"]):
        result = lens("payment", *files, stdin=write(FIRST))
        assert (result.returncode, len(result.stdout.splitlines())) == (0, 1)
        assert result.stderr == ""


def test_stage3_table(logs):
    result = lens("", *logs, "--by", "route", "--measure", "ms")
    lines = [line.split() for line in result.stdout.splitlines()]
    assert lines == [
        ["group", "count", "mean", "p95", "max"],
        ["/cart", "2", "7.0", "7", "7"],
        ["/pay", "2", "155.0", "300", "300"],
    ]


def test_stage3_table_as_json_and_top(logs):
    result = lens("", *logs, "--by", "level", "--top", "2", "--json")
    rows = [json.loads(line) for line in result.stdout.splitlines()]
    assert rows == [{"group": "(none)", "count": 1}, {"group": "error", "count": 1}]


def test_stage3_nothing_found(logs):
    result = lens("nonsense", logs[1])
    assert (result.returncode, result.stdout, result.stderr) == (1, "", "")
    assert lens("nonsense", logs[1], "--by", "route").returncode == 1


@pytest.mark.parametrize("arguments", [["ms>fast"], ["", "no-such-file.log"], ["", "-", "--measure", "ms"]])
def test_stage3_errors(arguments):
    result = lens(*arguments)
    assert result.returncode == 2
    assert result.stderr.strip()
    assert "Traceback" not in result.stderr


def test_stage3_bytes_that_are_not_text(tmp_path):
    path = tmp_path / "bad.log"
    path.write_bytes(b'\xff\xfe\n{"msg": "caf\xe9"}\n')
    result = lens("caf", path)
    assert result.returncode == 0
    assert "skipped 1 " in result.stderr


def test_stage3_stops_after_top_without_waiting_for_more():
    command = [sys.executable, str(PROGRAM), "", "--top", "1"]
    pipe = subprocess.PIPE
    with subprocess.Popen(command, stdin=pipe, stdout=pipe, stderr=pipe, text=True) as process:
        try:
            process.stdin.write(write(FIRST))
            process.stdin.flush()
            assert process.wait(timeout=20) == 0
            assert len(process.stdout.read().splitlines()) == 1
        finally:
            process.kill()
