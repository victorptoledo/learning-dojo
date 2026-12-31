from datetime import UTC, datetime

from boiler import Reading, read_log


def test_reads_a_local_time_as_utc(tmp_path):
    log = tmp_path / "log.csv"
    log.write_text("time,celsius\n2026-07-01 10:00,61.5\n", encoding="utf-8")
    assert read_log(log, "Europe/Lisbon") == (
        [Reading(datetime(2026, 7, 1, 9, 0, tzinfo=UTC), 61.5)],
        [],
    )
