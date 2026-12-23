import random
from dataclasses import replace
from ipaddress import IPv4Network

from lab import Lsa, Net, Router, neighbours, parse, table

NET = Net(IPv4Network("10.0.0.0/8"), "a", 0)
TEXT = """
node a b c d e
link a b cost 1
link b c cost 2 back 3
link c d cost 1
link d a cost 4
link d e cost 1
net 10.1.0.0/16 a
net 10.2.0.0/16 c cost 5
net 10.2.0.0/16 e
"""


class Wires:
    """Delivers messages between routers in a random order, some of them twice."""

    def __init__(self, text, seed):
        self.topology, self.rng = parse(text), random.Random(seed)
        self.routers, self.queue, self.delivered = {}, [], 0
        for name in self.topology.nodes:
            self.start(name)
        for link in self.topology.links:
            self.up(link.name)

    def start(self, name):
        self.routers[name] = Router(name, [n for n in self.topology.nets if n.node == name])

    def send(self, sender, messages):
        self.queue += [(sender, receiver, lsa) for receiver, lsa in messages]

    def up(self, name):
        a, b = name.split("-")
        self.send(a, self.routers[a].link_up(b, neighbours(self.topology, a)[b]))
        self.send(b, self.routers[b].link_up(a, neighbours(self.topology, b)[a]))

    def down(self, name):
        a, b = name.split("-")
        self.send(a, self.routers[a].link_down(b))
        self.send(b, self.routers[b].link_down(a))

    def settle(self):
        self.delivered = 0
        while self.queue:
            self.delivered += 1
            assert self.delivered < 5000, "the flood never ends"
            i = self.rng.randrange(len(self.queue))
            message = self.queue[i]
            if self.rng.random() < 0.8:
                self.queue.pop(i)
            sender, receiver, lsa = message
            self.send(receiver, self.routers[receiver].receive(sender, lsa))

    def check(self, names, down=frozenset()):
        for name in names:
            assert self.routers[name].table() == table(self.topology, name, down), name


def test_a_new_router():
    router = Router("a", [NET])
    assert router.database == {"a": Lsa("a", 1, (), (NET,))}
    assert router.table()[NET.prefix].hops == frozenset()


def test_link_up_and_down():
    router = Router("a", [NET])
    first = Lsa("a", 2, (("b", 5),), (NET,))
    assert router.link_up("b", 5) == [("b", first)]
    assert router.link_up("b", 5) == []
    second = Lsa("a", 3, (("b", 5), ("c", 1)), (NET,))
    assert sorted(router.link_up("c", 1)) == [("b", second), ("c", second)]
    third = replace(second, sequence=4, links=(("b", 7), ("c", 1)))
    assert sorted(router.link_up("b", 7)) == [("b", third), ("c", third)]
    assert router.link_down("b") == [("c", replace(third, sequence=5, links=(("c", 1),)))]
    assert router.link_down("b") == []


def joined():
    router = Router("a")
    router.link_up("b", 1)
    router.link_up("c", 1)
    return router


def test_news_is_flooded_to_the_others():
    router, lsa = joined(), Lsa("x", 5, (("b", 1),))
    assert router.receive("b", lsa) == [("c", lsa)]
    assert router.receive("c", lsa) == []
    assert router.receive("b", replace(lsa, sequence=6)) == [("c", replace(lsa, sequence=6))]
    assert router.database["x"].sequence == 6


def test_old_news_is_corrected():
    router, lsa = joined(), Lsa("x", 5, (("b", 1),))
    router.receive("b", lsa)
    assert router.receive("c", Lsa("x", 4, ())) == [("c", lsa)]
    assert router.receive("c", Lsa("x", 5, ())) == []
    assert router.database["x"] == lsa


def test_messages_of_strangers_are_ignored():
    router = joined()
    router.link_down("b")
    assert router.receive("b", Lsa("x", 1, ())) == []
    assert "x" not in router.database


def test_a_new_neighbour_receives_the_database():
    router = joined()
    lsas = [Lsa("x", 5, ()), Lsa("y", 2, ())]
    for lsa in lsas:
        router.receive("b", lsa)
    messages = router.link_up("d", 1)
    assert sorted(x.origin for to, x in messages if to == "d") == ["a", "x", "y"]
    assert [x.origin for to, x in messages if to == "b"] == ["a"]
    assert {x.origin for _, x in router.link_up("d", 2)} == {"a"}


def test_a_router_meets_its_own_past():
    router = joined()  # its sequence is 3
    old = Lsa("a", 40, (("z", 1),))
    new = Lsa("a", 41, (("b", 1), ("c", 1)))
    assert sorted(router.receive("b", old)) == [("b", new), ("c", new)]
    assert router.receive("b", new) == []
    assert router.receive("c", old) == [("c", new)]
    same_number = Lsa("a", 41, ())
    assert {x.sequence for _, x in router.receive("b", same_number)} == {42}


def test_a_link_needs_both_ends():
    router = joined()
    router.receive("b", Lsa("b", 1, (("a", 9), ("x", 1))))
    router.receive("b", Lsa("x", 1, ()))
    view = router.view()
    assert view.nodes == ("a", "b", "x")
    assert [(x.a, x.b, x.cost, x.back) for x in view.links] == [("a", "b", 1, 9)]


def test_all_the_routers_agree_whatever_the_order():
    for seed in range(25):
        wires = Wires(TEXT, seed)
        wires.settle()
        wires.check("abcde")
        assert len({str(sorted(r.database.items())) for r in wires.routers.values()}) == 1


def test_failures_and_repairs():
    for seed in range(25):
        wires = Wires(TEXT, seed)
        wires.settle()
        wires.down("b-c")
        wires.settle()
        wires.check("abcde", {"b-c"})
        wires.down("d-e")
        wires.settle()
        wires.check("abcd", {"b-c", "d-e"})
        wires.up("b-c")
        wires.up("d-e")
        wires.settle()
        wires.check("abcde")


def test_changes_in_the_middle_of_a_flood():
    for seed in range(25):
        wires = Wires(TEXT, seed)
        wires.down("a-b")
        wires.up("a-b")
        wires.down("c-d")
        wires.settle()
        wires.check("abcde", {"c-d"})


def test_a_router_dies_and_comes_back_without_memory():
    for seed in range(25):
        wires = Wires(TEXT, seed)
        for _ in range(3):
            wires.down("a-b")
            wires.up("a-b")
        wires.settle()
        for name, router in wires.routers.items():
            if name in "ac":
                wires.send(name, router.link_down("b"))
        wires.start("b")
        wires.settle()
        wires.check("acde", {"b"})
        wires.up("a-b")
        wires.up("b-c")
        wires.settle()
        wires.check("abcde")
