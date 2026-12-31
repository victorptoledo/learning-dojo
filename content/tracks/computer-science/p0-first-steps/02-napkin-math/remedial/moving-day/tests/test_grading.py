import pytest

from moving import faster, human, network_seconds, truck_bits_per_second, truck_seconds

TB = 10**12
GBIT = 10**9


def test_a_line_is_measured_in_bits():
    assert network_seconds(TB, GBIT) == pytest.approx(10_000)
    assert network_seconds(1, 10) == pytest.approx(1)


def test_the_truck_copies_twice():
    assert truck_seconds(0, 80, 10**9) == pytest.approx(3_600)
    assert truck_seconds(TB, 80, 10**9) == pytest.approx(3_600 + 2_000)


def test_who_is_faster():
    assert faster(100 * TB, 400, GBIT, 5 * 10**9) == "truck"
    assert faster(TB, 400, GBIT, 5 * 10**9) == "network"
    assert faster(100 * TB, 400, 100 * GBIT, 5 * 10**9) == "network"
    assert faster(0, 0, GBIT, 1) == "network"


def test_the_bandwidth_of_a_truck():
    assert truck_bits_per_second(100 * TB, 400) == pytest.approx(44.44e9, rel=1e-3)
    assert truck_bits_per_second(TB, 80) == pytest.approx(8 * TB / 3_600)


@pytest.mark.parametrize(
    ("seconds", "text"),
    [
        (0, "0.0 seconds"),
        (59, "59.0 seconds"),
        (60, "1.0 minutes"),
        (90, "1.5 minutes"),
        (3_599, "60.0 minutes"),
        (3_600, "1.0 hours"),
        (86_400, "1.0 days"),
        (864_000, "10.0 days"),
    ],
)
def test_times_in_words(seconds, text):
    assert human(seconds) == text
