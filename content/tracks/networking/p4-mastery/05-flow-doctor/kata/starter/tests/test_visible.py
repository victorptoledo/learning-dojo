from tracegen import Trace

from flowdoctor import Segment, diagnose, parse


def test_one_line():
    line = "0.041000 IP 10.0.0.5.51000 > 203.0.113.9.443: Flags [P.], seq 1:518, ack 1, win 502, length 517"
    assert parse(line) == [
        Segment(0.041, "10.0.0.5", 51000, "203.0.113.9", 443, "P.", 1, 1, 502, None, 517)
    ]


def test_a_firewall_that_says_nothing():
    trace = Trace().client(0, "S").client(1, "S").client(3, "S")
    assert diagnose(parse(trace.text())).verdict == "no answer"


def test_a_normal_exchange():
    trace = Trace().handshake().client(0.05, "P.", 500).server(0.1, "P.", 1200).client(0.1, ".")
    assert diagnose(parse(trace.text())).verdict == "healthy"
