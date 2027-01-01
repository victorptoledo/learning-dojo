from datetime import timedelta

import pytest
from availability import downtime_per_year, parallel, serial
from estimates import (
    in_flight,
    peak,
    requests_per_second,
    servers_needed,
    storage_bytes,
)


def test_requests_per_second_round_up():
    assert requests_per_second(10_000_000, 20) == 2315
    assert requests_per_second(1, 1) == 1, "one request a day still needs capacity"
    assert requests_per_second(0, 50) == 0
    assert requests_per_second(86_400, 1) == 1
    assert requests_per_second(86_401, 1) == 2
    with pytest.raises(ValueError):
        requests_per_second(-1, 1)


def test_the_peak_is_the_average_times_the_factor_rounded_up():
    assert peak(2315, 3) == 6945
    assert peak(3, 1.2) == 4
    assert peak(10, 1) == 10
    with pytest.raises(ValueError):
        peak(10, 0.5)


def test_storage_counts_every_replica_and_stays_exact():
    assert storage_bytes(5_000_000, 2_000_000, 365, 3) == 5_000_000 * 2_000_000 * 365 * 3
    assert storage_bytes(0, 2_000_000, 365, 3) == 0
    big = storage_bytes(2**53 + 1, 3, 1, 1)
    assert (big, type(big)) == (3 * (2**53 + 1), int), "counts are exact integers"
    with pytest.raises(ValueError):
        storage_bytes(-1, 10, 1, 1)


def test_servers_keep_headroom_and_one_spare():
    assert servers_needed(7000, 1000, 70) == 11, "10 to stay under 70 %, plus a spare"
    assert servers_needed(7000, 1000, 100) == 8
    assert servers_needed(1, 1000, 50) == 2
    assert servers_needed(0, 1000, 50) == 1, "even with no traffic you keep the spare"
    for arguments in [(100, 0, 50), (100, 10, 0), (100, 10, 101)]:
        with pytest.raises(ValueError):
            servers_needed(*arguments)


def test_littles_law_gives_the_requests_in_flight():
    assert in_flight(2000, timedelta(milliseconds=50)) == 100
    assert in_flight(7000, timedelta(milliseconds=200)) == 1400
    assert in_flight(3, timedelta(milliseconds=1)) == 1, "a fraction of a request is still one"
    assert in_flight(0, timedelta(seconds=1)) == 0
    with pytest.raises(ValueError):
        in_flight(1, timedelta(seconds=-1))


def test_serial_components_multiply():
    assert serial(0.9999, 0.999, 0.9995) == pytest.approx(0.9999 * 0.999 * 0.9995, abs=1e-12)
    assert serial(0.999) == pytest.approx(0.999, abs=1e-12)
    with pytest.raises(ValueError):
        serial()
    with pytest.raises(ValueError):
        serial(0.99, 99.9)


def test_parallel_copies_multiply_the_unavailability():
    assert parallel(0.99, 2) == pytest.approx(0.9999, abs=1e-12)
    assert parallel(0.9, 3) == pytest.approx(0.999, abs=1e-12)
    assert parallel(0.95, 1) == pytest.approx(0.95, abs=1e-12)
    with pytest.raises(ValueError):
        parallel(0.99, 0)
    with pytest.raises(ValueError):
        parallel(-0.1, 2)


def test_downtime_per_year_for_the_usual_nines():
    assert downtime_per_year(0.999) == timedelta(hours=8, minutes=45, seconds=36)
    assert downtime_per_year(0.9999) == timedelta(seconds=3154), "about 52.6 minutes"
    assert downtime_per_year(0) == timedelta(days=365)
    assert downtime_per_year(1) == timedelta(0)
    with pytest.raises(ValueError):
        downtime_per_year(1.5)
