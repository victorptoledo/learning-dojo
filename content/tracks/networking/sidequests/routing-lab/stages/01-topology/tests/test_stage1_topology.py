from ipaddress import IPv4Network

import pytest
from lab import Link, Net, Topology, islands, neighbours, parse, weak_points

TEXT = """
# four cities
node sp rj
node poa bh   # more
link sp rj cost 10 back 15 capacity 10000
link rj bh cost 5
link poa sp capacity 200 cost 20
net 10.1.0.0/16 sp
net 10.2.0.0/16 bh cost 3
net 0.0.0.0/0 poa cost 100
net 10.2.0.0/16 poa
"""

RING = "node a b c d\nlink a b\nlink b c\nlink c d\nlink d a\n"


def test_parse():
    assert parse(TEXT) == Topology(
        ("bh", "poa", "rj", "sp"),
        (
            Link("sp", "rj", 10, 15, 10000),
            Link("rj", "bh", 5, 5, 1000),
            Link("poa", "sp", 20, 20, 200),
        ),
        (
            Net(IPv4Network("10.1.0.0/16"), "sp", 0),
            Net(IPv4Network("10.2.0.0/16"), "bh", 3),
            Net(IPv4Network("0.0.0.0/0"), "poa", 100),
            Net(IPv4Network("10.2.0.0/16"), "poa", 0),
        ),
    )
    assert parse("") == Topology((), (), ())


def test_the_name_of_a_link():
    assert [link.name for link in parse(TEXT).links] == ["rj-sp", "bh-rj", "poa-sp"]


@pytest.mark.parametrize(
    "line",
    [
        "router c", "node", "node a", "node c c", "node c-d", "link a", "link a z", "link a a",
        "link b a", "link b c0 cost", "link b c0 cost 0", "link b c0 cost -1", "link b c0 cost x",
        "link b c0 cost 1.5", "link b c0 cost 1 cost 1", "link b c0 speed 1", "link b c0 back 0",
        "net 10.0.0.0/8", "net 10.0.0.1/8 a", "net 10.0.0.0/33 a", "net 10.0.0.0/8 z",
        "net 10.0.0.0/8 a cost -1", "net 10.0.0.0/8 a capacity 1", "net ::/0 a", "net 10.9.0.0/16 a cost 2",
    ],
)  # fmt: skip
def test_bad_lines(line):
    with pytest.raises(ValueError, match=r"^line 5: "):
        parse(f"node a b c0\nlink a b\n\nnet 10.9.0.0/16 a\n{line}\n")


def test_nodes_must_come_before():
    with pytest.raises(ValueError, match=r"^line 1: "):
        parse("link a b\nnode a b\n")


def test_neighbours():
    t = parse(TEXT)
    assert neighbours(t, "sp") == {"rj": 10, "poa": 20}
    assert neighbours(t, "rj") == {"sp": 15, "bh": 5}
    assert neighbours(t, "sp", {"rj-sp"}) == {"poa": 20}
    assert neighbours(t, "sp", {"poa"}) == {"rj": 10}
    assert neighbours(t, "sp", {"sp"}) == {}


def test_islands():
    t = parse(RING + "node e f\nlink f e\nnode g\n")
    assert islands(t) == [["a", "b", "c", "d"], ["e", "f"], ["g"]]
    assert islands(t, {"a-b", "c-d", "g"}) == [["a", "d"], ["b", "c"], ["e", "f"]]
    assert islands(t, {"a", "c", "e", "f", "g"}) == [["b"], ["d"]]
    assert islands(parse("")) == []


def test_weak_points():
    assert weak_points(parse(TEXT)) == ["bh-rj", "poa-sp", "rj", "rj-sp", "sp"]
    assert weak_points(parse(RING)) == []
    assert weak_points(parse(RING + "node e\nlink e a\n")) == ["a", "a-e"]
    assert weak_points(parse("node a b c\nlink b c\n")) == ["b-c"]
