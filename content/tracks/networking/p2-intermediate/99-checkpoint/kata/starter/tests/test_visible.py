from internet import ROOT, Clock, Internet

from resolver import Answer, Record, Resolver


def resolver(net, clock=None):
    return Resolver(net.query, [ROOT], clock or Clock())


def test_from_the_root_to_the_answer():
    net = Internet()
    assert resolver(net).resolve("www.example.com", "A") == Answer(
        "NOERROR", [Record("www.example.com", "A", 300, "192.0.2.80")]
    )
    assert [server for server, _, _ in net.log] == [ROOT, "192.5.6.30", "192.0.2.53"]


def test_the_second_time_comes_from_the_cache():
    net = Internet()
    client = resolver(net)
    client.resolve("www.example.com", "A")
    client.resolve("www.example.com", "A")
    assert len(net.log) == 3


def test_a_name_that_does_not_exist():
    assert resolver(Internet()).resolve("nope.example.com", "A") == Answer("NXDOMAIN", [])
