from bgp import Roa, Route, Speaker, best, validity


def test_the_shortest_path_wins_when_the_policy_is_equal():
    long, short = Route("192.0.2.0/24", (10, 20, 30), "10.0.0.1"), Route("192.0.2.0/24", (40, 30), "10.0.0.2")
    assert best([long, short]) == short


def test_policy_beats_length():
    speaker = Speaker(65000, {"10.0.0.1": "customer", "10.0.0.2": "provider"})
    speaker.receive(Route("192.0.2.0/24", (10, 20, 30), "10.0.0.1"))
    speaker.receive(Route("192.0.2.0/24", (30,), "10.0.0.2"))
    assert speaker.table()["192.0.2.0/24"].neighbour == "10.0.0.1"


def test_a_hijack_is_invalid():
    roas = [Roa("192.0.2.0/24", 24, 30)]
    assert validity(roas, Route("192.0.2.0/24", (10, 666), "10.0.0.1")) == "invalid"
