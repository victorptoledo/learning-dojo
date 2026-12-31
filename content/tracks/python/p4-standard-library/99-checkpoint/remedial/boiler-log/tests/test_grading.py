import json
import os
from datetime import UTC, date, datetime

import pytest
from boiler import Reading, daily_max, read_log, save_report


def utc(*parts):
    return datetime(*parts, tzinfo=UTC)


@pytest.fixture
def log(tmp_path):
    def write(text, encoding="utf-8"):
        path = tmp_path / "log.csv"
        path.write_bytes(text.encode(encoding))
        return path

    return write


def test_a_file_from_excel(log):
    path = log("time,celsius\r\n2026-01-05 08:30,60\r\n", "utf-8-sig")
    assert read_log(path, "Europe/Lisbon") == ([Reading(utc(2026, 1, 5, 8, 30), 60.0)], [])


def test_the_columns_can_come_in_any_order(log):
    path = log("celsius,time\n60,2026-01-05 08:30\n")
    assert read_log(path, "UTC") == ([Reading(utc(2026, 1, 5, 8, 30), 60.0)], [])


def test_bad_rows_are_numbered_like_an_editor_does(log):
    rows = [
        "time,celsius",
        "2026-01-05 08:30,60",
        "",
        "2026-02-30 08:30,60",
        "2026-1-5 8:30,60",
        "2026-01-05 08:30,hot",
        "2026-01-05 08:30",
        "2026-01-05 09:30,61",
    ]
    readings, bad = read_log(log("\n".join(rows)), "UTC")
    assert [reading.celsius for reading in readings] == [60.0, 61.0]
    assert bad == [4, 5, 6, 7]


def test_the_offset_changes_with_the_season(log):
    path = log("time,celsius\n2026-01-05 12:00,1\n2026-07-05 12:00,2\n")
    readings, _ = read_log(path, "America/New_York")
    assert [reading.at for reading in readings] == [utc(2026, 1, 5, 17), utc(2026, 7, 5, 16)]


def test_a_repeated_hour_means_the_first_one(log):
    path = log("time,celsius\n2026-10-25 01:30,1\n")
    readings, _ = read_log(path, "Europe/Lisbon")
    assert readings[0].at == utc(2026, 10, 25, 0, 30)


def test_daily_max_uses_the_local_day():
    readings = [
        Reading(utc(2026, 7, 2, 1), 50.0),
        Reading(utc(2026, 7, 2, 12), 70.0),
        Reading(utc(2026, 7, 1, 12), 65.0),
    ]
    report = daily_max(readings, "America/New_York")
    assert report == {date(2026, 7, 1): 65.0, date(2026, 7, 2): 70.0}
    assert list(report) == [date(2026, 7, 1), date(2026, 7, 2)]


def test_daily_max_below_zero():
    assert daily_max([Reading(utc(2026, 1, 1), -5.0)], "UTC") == {date(2026, 1, 1): -5.0}
    assert daily_max([], "UTC") == {}


def test_save_report_replaces_the_file(tmp_path):
    target = tmp_path / "report.json"
    target.write_text("old", encoding="utf-8")
    save_report({date(2026, 11, 14): 61.5}, target)
    assert json.loads(target.read_text(encoding="utf-8")) == {"2026-11-14": 61.5}
    assert os.listdir(tmp_path) == ["report.json"]


def test_save_report_moves_a_finished_file_from_the_same_folder(tmp_path, monkeypatch):
    target = tmp_path / "report.json"
    moves = []
    real = os.replace

    def spy(source, destination, **kwargs):
        with open(source, encoding="utf-8") as file:
            moves.append((os.path.dirname(os.fspath(source)), json.load(file)))
        real(source, destination, **kwargs)

    monkeypatch.setattr(os, "replace", spy)
    save_report({date(2026, 11, 14): 61.5}, target)
    assert moves == [(str(tmp_path), {"2026-11-14": 61.5})]


def test_a_failed_save_keeps_the_old_file_and_leaves_nothing_behind(tmp_path, monkeypatch):
    target = tmp_path / "report.json"
    target.write_text("old", encoding="utf-8")

    def fail(*args, **kwargs):
        raise PermissionError("in use")

    monkeypatch.setattr(os, "replace", fail)
    with pytest.raises(PermissionError):
        save_report({date(2026, 11, 14): 61.5}, target)
    assert target.read_text(encoding="utf-8") == "old"
    assert os.listdir(tmp_path) == ["report.json"]
