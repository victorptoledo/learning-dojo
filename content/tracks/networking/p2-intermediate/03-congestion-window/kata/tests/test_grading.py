import math

import pytest

from congestion import CongestionWindow, RttEstimator, rounds, throughput


def test_the_variance_is_updated_before_the_mean():
    rtt = RttEstimator(min_rto=0.2)
    rtt.sample(0.1)
    rtt.sample(0.2)
    assert rtt.rttvar == pytest.approx(0.75 * 0.05 + 0.25 * 0.1)
    assert rtt.srtt == pytest.approx(0.1125)
    assert rtt.rto == pytest.approx(0.1125 + 4 * 0.0625)


def test_before_any_sample():
    rtt = RttEstimator()
    assert (rtt.srtt, rtt.rttvar, rtt.rto) == (None, None, 1.0)


def test_the_rto_stays_between_its_limits():
    rtt = RttEstimator()
    rtt.sample(0.01)
    assert rtt.rto == 1.0
    slow = RttEstimator(max_rto=5)
    slow.sample(4)
    assert slow.rto == 5


def test_a_steady_path_keeps_a_small_margin():
    rtt = RttEstimator(min_rto=0, granularity=0.01)
    for _ in range(200):
        rtt.sample(0.1)
    assert rtt.rto == pytest.approx(0.11, abs=1e-6)


def test_karn_ignores_retransmitted_segments():
    rtt = RttEstimator()
    rtt.sample(3, retransmitted=True)
    assert rtt.srtt is None and rtt.rto == 1.0
    rtt.sample(0.5)
    rtt.sample(9, retransmitted=True)
    assert rtt.srtt == 0.5


def test_backoff_doubles_to_the_maximum_until_a_new_sample():
    rtt = RttEstimator()
    rtt.sample(0.5)
    seen = []
    for _ in range(7):
        rtt.backoff()
        seen.append(rtt.rto)
    assert seen == [3, 6, 12, 24, 48, 60, 60]
    rtt.sample(8, retransmitted=True)
    assert rtt.rto == 60, "a retransmitted sample must not undo the backoff"
    rtt.sample(0.5)
    assert rtt.rto == pytest.approx(0.5 + 4 * 0.1875)


def test_the_start():
    window = CongestionWindow()
    assert (window.cwnd, window.ssthresh, window.in_recovery) == (14_600, math.inf, False)


def test_slow_start_doubles_each_round_and_counts_small_acks():
    window = CongestionWindow(mss=1000)
    for _ in range(10):
        window.on_ack(1000)
    assert window.cwnd == 20_000
    window.on_ack(300)
    assert window.cwnd == 20_300
    window.on_ack(5000)
    assert window.cwnd == 21_300, "one ACK never adds more than one segment"


def test_fast_retransmit_on_the_third_duplicate_only():
    window = CongestionWindow(mss=1000)
    window.cwnd = 20_000
    assert [window.on_duplicate_ack(20_000) for _ in range(3)] == [False, False, True]
    assert (window.ssthresh, window.cwnd, window.in_recovery) == (10_000, 13_000, True)
    assert window.on_duplicate_ack(20_000) is False
    assert (window.ssthresh, window.cwnd) == (10_000, 14_000)


def test_a_new_ack_ends_recovery_at_ssthresh():
    window = CongestionWindow(mss=1000)
    for _ in range(5):
        window.on_duplicate_ack(20_000)
    window.on_ack(8000)
    assert (window.cwnd, window.in_recovery) == (10_000, False)
    window.on_ack(1000)
    assert window.cwnd == 10_100, "congestion avoidance: mss*mss // cwnd"


def test_two_duplicates_then_a_new_ack_start_the_count_again():
    window = CongestionWindow(mss=1000)
    window.on_duplicate_ack(10_000)
    window.on_duplicate_ack(10_000)
    window.on_ack(1000)
    assert not window.on_duplicate_ack(10_000) and not window.on_duplicate_ack(10_000)
    assert window.on_duplicate_ack(10_000)


def test_a_timeout_is_the_expensive_loss():
    window = CongestionWindow(mss=1000)
    window.cwnd = 40_000
    window.on_timeout(40_000)
    assert (window.cwnd, window.ssthresh) == (1000, 20_000)
    for _ in range(19):
        window.on_ack(1000)
    assert window.cwnd == 20_000
    window.on_ack(1000)
    assert window.cwnd == 20_050


def test_a_timeout_ends_recovery_and_clears_duplicates():
    window = CongestionWindow(mss=1000)
    for _ in range(3):
        window.on_duplicate_ack(20_000)
    window.on_timeout(20_000)
    assert window.in_recovery is False
    assert not window.on_duplicate_ack(1000) and not window.on_duplicate_ack(1000)


def test_ssthresh_never_goes_below_two_segments():
    window = CongestionWindow(mss=1000)
    window.on_timeout(1000)
    assert window.ssthresh == 2000


def test_avoidance_always_grows():
    window = CongestionWindow(mss=100)
    window.cwnd, window.ssthresh = 1_000_000, 500_000
    window.on_ack(100)
    assert window.cwnd == 1_000_001


@pytest.mark.parametrize(("size", "expected"), [
    (0, 0), (1, 1), (14_600, 1), (14_601, 2), (43_800, 2), (43_801, 3), (300_000, 5),
])
def test_rounds(size, expected):
    assert rounds(size) == expected


def test_rounds_with_the_old_initial_window():
    assert rounds(14_600, initial=2) == 3


def test_throughput_is_limited_by_the_window_or_by_the_link():
    assert throughput(65_535, 0.1, 1e9) == pytest.approx(5_242_800)
    assert throughput(16_000_000, 0.1, 1e9) == 1e9
