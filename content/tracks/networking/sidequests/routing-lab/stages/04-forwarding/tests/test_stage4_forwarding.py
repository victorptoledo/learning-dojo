from collections import Counter
from ipaddress import IPv4Network

from lab import Route, Trace, choose, converge, find, forward, parse, tables

TEXT = """
node a b c d
link a b cost 1
link b c cost 1
link c d cost 1
link d a cost 5
net 10.0.0.0/8 d
net 10.1.0.0/16 a
"""
DIAMOND = """
node a b c d
link a b
link a c
link b d
link c d
net 10.0.0.0/8 d
"""


def r(*hops):
    return Route(1, frozenset(hops))


def test_find():
    routes = {
        IPv4Network("0.0.0.0/0"): r("x"), IPv4Network("10.0.0.0/8"): r("y"),
        IPv4Network("10.1.0.0/16"): r("z"),
    }  # fmt: skip
    assert find(routes, "10.1.2.3") == r("z")
    assert find(routes, "10.2.2.3") == r("y")
    assert find(routes, "9.9.9.9") == r("x")
    assert find({}, "9.9.9.9") is None


def test_choose():
    assert choose("a", {"b"}, "any") == "b"
    hops = frozenset("bcd")
    # crc32("a|1") = 1677741765, crc32("b|1") = 1715925148, crc32("a|2") = 4245233535
    assert [choose("a", hops, "1"), choose("b", hops, "1"), choose("a", hops, "2")] == [
        "bcd"[1677741765 % 3], "bcd"[1715925148 % 3], "bcd"[4245233535 % 3],
    ]  # fmt: skip


def test_forward():
    t = tables(parse(TEXT))
    assert forward(t, "a", "10.9.9.9") == Trace("delivered", ("a", "b", "c", "d"))
    assert forward(t, "c", "10.1.0.1") == Trace("delivered", ("c", "b", "a"))
    assert forward(t, "d", "10.9.9.9") == Trace("delivered", ("d",))
    assert forward(t, "a", "11.0.0.1") == Trace("no route", ("a",))
    assert forward({}, "a", "10.0.0.1") == Trace("no route", ("a",))


def test_tables_that_have_not_heard_of_a_failure():
    t = tables(parse(TEXT))
    assert forward(t, "a", "10.9.9.9", down={"b-c"}) == Trace("dead end", ("a", "b"))
    assert forward(t, "a", "10.9.9.9", down={"c"}) == Trace("dead end", ("a", "b"))
    assert forward(t, "a", "10.9.9.9", down={"a-d"}).outcome == "delivered"


def test_loops():
    here = IPv4Network("10.0.0.0/8")
    t = {"a": {here: r("b")}, "b": {here: r("c")}, "c": {here: r("b")}}
    assert forward(t, "a", "10.0.0.1") == Trace("loop", ("a", "b", "c", "b"))


def test_flows_are_spread_and_each_one_is_constant():
    t = tables(parse(DIAMOND))
    paths = [forward(t, "a", "10.0.0.1", f"flow {i}").nodes for i in range(400)]
    assert paths == [forward(t, "a", "10.0.0.1", f"flow {i}").nodes for i in range(400)]
    count = Counter(path[1] for path in paths)
    assert set(count) == {"b", "c"}
    assert min(count.values()) > 140


def test_a_micro_loop():
    topology = parse(TEXT)
    down = {"c-d"}
    before, after = tables(topology), tables(topology, down)
    traces = converge(before, after, ["c", "b", "a"], "a", "10.9.9.9", down=down)
    assert traces == [
        Trace("dead end", ("a", "b", "c")),
        Trace("loop", ("a", "b", "c", "b")),
        Trace("loop", ("a", "b", "a")),
        Trace("delivered", ("a", "d")),
    ]


def test_another_order_has_no_loop():
    topology = parse(TEXT)
    down = {"c-d"}
    before, after = tables(topology), tables(topology, down)
    traces = converge(before, after, ["a", "b", "c", "d"], "c", "10.9.9.9", down=down)
    assert [t.outcome for t in traces] == ["dead end", "dead end", "dead end", "delivered", "delivered"]
    assert before == tables(topology)


def test_a_node_without_a_new_table():
    topology = parse(TEXT)
    before, after = tables(topology), tables(topology, {"b"})
    traces = converge(before, after, ["b"], "a", "10.9.9.9")
    assert traces[-1] == Trace("no route", ("a", "b"))
