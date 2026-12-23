from congestion import CongestionWindow, RttEstimator, rounds


def test_the_first_sample():
    rtt = RttEstimator()
    rtt.sample(0.5)
    assert (rtt.srtt, rtt.rttvar, rtt.rto) == (0.5, 0.25, 1.5)


def test_slow_start_adds_a_segment_per_ack():
    window = CongestionWindow(mss=1000)
    window.on_ack(1000)
    assert window.cwnd == 11_000


def test_a_small_page_fits_in_one_round():
    assert rounds(14_000) == 1
