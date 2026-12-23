import random
from ipaddress import IPv4Network

from lab import Link, Route, Topology, parse, spf, table, tables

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

DIAMOND = """
node a b c d e
link a b cost 1
link a c cost 1
link b d cost 1
link c d cost 1
link d e cost 1
link a e cost 9
net 10.0.0.0/8 e
net 10.5.0.0/16 b cost 3
net 10.5.0.0/16 d cost 1
net 10.6.0.0/16 a
net 10.6.0.0/16 d
"""


def net(text):
    return IPv4Network(text)


def r(cost, *hops):
    return Route(cost, frozenset(hops))


def test_costs_depend_on_the_direction():
    t = parse(TEXT)
    assert spf(t, "bh") == {"bh": r(0), "rj": r(5, "rj"), "sp": r(20, "rj"), "poa": r(40, "rj")}
    assert spf(t, "poa") == {"poa": r(0), "sp": r(20, "sp"), "rj": r(30, "sp"), "bh": r(35, "sp")}


def test_ties_are_kept_and_inherited():
    t = parse(DIAMOND)
    assert spf(t, "a") == {
        "a": r(0), "b": r(1, "b"), "c": r(1, "c"), "d": r(2, "b", "c"), "e": r(3, "b", "c"),
    }  # fmt: skip
    assert spf(t, "b")["c"] == r(2, "a", "d")


def test_failures():
    t = parse(DIAMOND)
    assert spf(t, "a", {"b"})["e"] == r(3, "c")
    assert spf(t, "a", {"b", "a-c"}) == {"a": r(0), "e": r(9, "e"), "d": r(10, "e"), "c": r(11, "e")}
    assert spf(t, "a", {"a"}) == {}


def test_a_direct_link_ties_with_a_longer_path():
    t = parse("node a b c\nlink a b cost 2\nlink a c\nlink c b\n")
    assert spf(t, "a")["b"] == r(2, "b", "c")


def test_table():
    t = parse(TEXT)
    assert table(t, "rj") == {
        net("10.1.0.0/16"): r(15, "sp"),
        net("10.2.0.0/16"): r(8, "bh"),
        net("0.0.0.0/0"): r(135, "sp"),
    }
    assert table(t, "poa")[net("10.2.0.0/16")] == r(0)
    assert table(t, "rj", {"rj-sp"}) == {net("10.2.0.0/16"): r(8, "bh")}


def test_several_nodes_with_the_same_network():
    t = parse(DIAMOND)
    assert table(t, "a")[net("10.5.0.0/16")] == r(3, "b", "c")
    assert table(t, "b")[net("10.5.0.0/16")] == r(2, "d")
    assert table(t, "b")[net("10.6.0.0/16")] == r(1, "a", "d")
    assert table(t, "a")[net("10.6.0.0/16")] == r(0)


def test_a_tie_with_itself_is_local():
    text = "node a b\nlink a b cost 2\nnet 10.0.0.0/8 a cost 2\nnet 10.0.0.0/8 b\n"
    assert table(parse(text), "a") == {net("10.0.0.0/8"): r(2)}
    lines = text.splitlines()
    swapped = "\n".join([*lines[:2], lines[3], lines[2]])
    assert table(parse(swapped), "a") == {net("10.0.0.0/8"): r(2)}


def test_tables():
    t = parse(DIAMOND)
    everything = tables(t, {"b"})
    assert list(everything) == ["a", "c", "d", "e"]
    assert everything["d"] == table(t, "d", {"b"})


def test_against_a_slower_algorithm():
    rng = random.Random(7)
    for _ in range(40):
        names = [f"n{i}" for i in range(7)]
        links = [
            Link(a, b, rng.randint(1, 4), rng.randint(1, 4))
            for i, a in enumerate(names) for b in names[i + 1 :] if rng.random() < 0.45
        ]  # fmt: skip
        step = {(x.a, x.b): x.cost for x in links} | {(x.b, x.a): x.back for x in links}
        far = {(a, b): 0 if a == b else step.get((a, b), 10**6) for a in names for b in names}
        for k in names:
            for a in names:
                for b in names:
                    far[a, b] = min(far[a, b], far[a, k] + far[k, b])
        for a in names:
            expected = {
                b: r(far[a, b], *(h for h in names if (a, h) in step and b != a
                                  and step[a, h] + far[h, b] == far[a, b]))
                for b in names if far[a, b] < 10**6
            }  # fmt: skip
            assert spf(Topology(tuple(names), tuple(links), ()), a) == expected


def test_a_large_network_is_quick():
    size = 30
    names = [f"n{i:03}" for i in range(size * size)]
    links = [Link(names[i], names[i + 1], 1, 1) for i in range(size * size - 1) if (i + 1) % size]
    links += [Link(names[i], names[i + size], 1, 1) for i in range(size * (size - 1))]
    routes = spf(Topology(tuple(names), tuple(links), ()), names[0])
    assert routes[names[-1]] == r(2 * size - 2, "n001", f"n{size:03}")
