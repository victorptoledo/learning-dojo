import pytest
from tracegen import Trace

from flowdoctor import diagnose, parse, summary


def verdict(trace):
    return diagnose(parse(trace.text())).verdict


def test_parse_every_field_and_skip_noise():
    text = """
tcpdump: listening on eth0, link-type EN10MB (Ethernet)
0.000000 IP 10.0.0.5.51000 > 203.0.113.9.443: Flags [S], seq 0, win 64240, options [mss 1460,sackOK,nop,wscale 7], length 0
0.040000 ARP, Request who-has 10.0.0.1 tell 10.0.0.5, length 28

0.040100 IP 10.0.0.5.51000 > 203.0.113.9.443: Flags [.], ack 1, win 502, length 0
3 packets captured
"""
    first, second = parse(text)
    assert (first.seq, first.ack, first.win, first.mss, first.flags, first.length) == (0, None, 64240, 1460, "S", 0)
    assert (second.seq, second.ack, second.win, second.mss) == (None, 1, 502, None)
    assert parse("") == []


def test_summary_of_a_clean_exchange():
    trace = Trace().handshake(rtt=0.04).client(0.05, "P.", 500).server(0.1, "P.", 1200).server(0.1, "P.", 300)
    assert summary(parse(trace.text())) == {
        "rtt": 0.04, "client_retransmissions": 0, "server_retransmissions": 0, "client_bytes": 500, "server_bytes": 1500,
    }


def test_the_rtt_is_measured_from_the_last_syn():
    trace = Trace().client(0, "S").client(1, "S").server(1.03, "S.").client(1.031, ".")
    facts = summary(parse(trace.text()))
    assert (facts["rtt"], facts["client_retransmissions"]) == (0.03, 1)
    assert summary(parse(Trace().client(0, "S").text()))["rtt"] is None


def test_repeated_data_counts_once_in_the_bytes():
    trace = Trace().handshake().client(0.05, "P.", 500).client(0.3, "P.", 500, again=True).server(0.4, ".")
    facts = summary(parse(trace.text()))
    assert (facts["client_retransmissions"], facts["client_bytes"]) == (1, 500)


def test_acks_are_not_retransmissions():
    trace = Trace().handshake().server(0.1, "P.", 100).client(0.1, ".").client(0.2, ".").client(0.3, ".")
    assert summary(parse(trace.text()))["client_retransmissions"] == 0


def test_refused():
    assert verdict(Trace().client(0, "S").server(0.04, "R.")) == "refused"


def test_a_path_mtu_black_hole_on_the_way_down():
    trace = Trace().handshake().client(0.05, "P.", 300).server(0.09, ".").server(0.1, "P.", 200).client(0.11, ".")
    trace.server(0.2, ".", 1460).server(0.5, ".", 1460, again=True).server(1.1, ".", 1460, again=True)
    assert verdict(trace) == "black hole"


def test_a_black_hole_on_the_way_up():
    trace = Trace().handshake().client(0.05, ".", 1460)
    trace.client(0.3, ".", 1460, again=True).client(0.9, ".", 1460, again=True)
    assert verdict(trace) == "black hole"


def test_two_copies_are_only_bad_luck():
    trace = Trace().handshake().client(0.05, ".", 1460).client(0.3, ".", 1460, again=True)
    assert verdict(trace) == "lossy"


def test_stalled_when_size_is_not_the_reason():
    trace = Trace().handshake().client(0.05, ".", 1460).server(0.09, ".")
    trace.client(5, "P.", 20).client(5.3, "P.", 20, again=True).client(5.9, "P.", 20, again=True)
    assert verdict(trace) == "stalled"


def test_acknowledged_in_the_end_is_not_a_black_hole():
    trace = Trace().handshake().client(0.05, ".", 1460).client(0.3, ".", 1460, again=True)
    trace.client(0.9, ".", 1460, again=True).server(0.95, ".")
    assert verdict(trace) == "lossy"


def test_a_receiver_that_does_not_read():
    trace = Trace().handshake().client(0.05, "P.", 1000).server(0.09, ".", win=0).server(4, ".", win=65535)
    assert verdict(trace) == "receiver full"


def test_a_reset_has_no_window_worth_reading():
    trace = Trace().handshake().client(0.05, "P.", 300).server(0.09, "R", win=0)
    assert verdict(trace) == "reset"


def test_a_reset_from_the_client():
    assert verdict(Trace().handshake().client(0.05, "P.", 300).server(0.1, "P.", 10).client(0.11, "R.")) == "reset"


def busy(losses):
    trace = Trace().handshake().client(0.05, "P.", 300)
    for i in range(99):
        trace.server(0.1 + i / 1000, ".", 1460)
        if i < losses:
            trace.server(0.1 + i / 1000, ".", 1460, again=True)
    return trace.client(0.3, ".")


def test_lossy_over_two_percent():
    assert verdict(busy(2)) == "healthy"
    assert verdict(busy(3)) == "lossy"


def test_slow_server():
    trace = Trace().handshake(rtt=0.04).client(0.05, "P.", 300).server(0.09, ".").server(2.5, "P.", 900).client(2.5, ".")
    assert verdict(trace) == "slow server"


def test_far_is_not_slow():
    trace = Trace().handshake(rtt=0.6).client(0.7, "P.", 300).server(1.9, "P.", 900).client(1.9, ".")
    assert verdict(trace) == "healthy"


def test_the_first_row_wins():
    trace = Trace().handshake().client(0.05, ".", 1460).client(0.3, ".", 1460, again=True)
    trace.client(0.9, ".", 1460, again=True).client(9, "R.")
    assert verdict(trace) == "black hole"


def test_an_empty_capture():
    with pytest.raises(ValueError):
        diagnose([])
