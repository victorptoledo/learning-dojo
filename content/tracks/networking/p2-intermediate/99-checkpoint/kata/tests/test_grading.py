from dataclasses import replace

import pytest
from internet import COM, EXAMPLE, ROOT, Clock, Internet

from resolver import Answer, Record, Reply, Resolver


def make(net=None, roots=None):
    net = net or Internet()
    clock = Clock()
    return net, clock, Resolver(net.query, roots or [ROOT], clock)


def values(answer):
    return [record.value for record in answer.records]


# ---- referrals -------------------------------------------------------------------------

def test_case_and_the_final_dot_do_not_matter():
    net, _, client = make()
    assert values(client.resolve("WWW.Example.COM.", "A")) == ["192.0.2.80"]
    client.resolve("www.example.com", "A")
    assert len(net.log) == 3


def test_a_name_server_without_glue_is_resolved_first():
    _, _, client = make()
    assert values(client.resolve("shop.org", "A")) == ["198.51.100.10"]


def test_several_records_and_other_types():
    _, _, client = make()
    assert values(client.resolve("example.com", "MX")) == ["10 mail.example.com", "20 mail2.example.com"]


def test_a_name_without_that_type():
    _, _, client = make()
    assert client.resolve("www.example.com", "AAAA") == Answer("NOERROR", [])


# ---- failures and lies -----------------------------------------------------------------

def test_the_next_server_is_tried_after_a_timeout():
    net, _, client = make(roots=["203.0.113.1", ROOT])
    assert values(client.resolve("www.example.com", "A")) == ["192.0.2.80"]
    assert net.log[0][0] == "203.0.113.1"


@pytest.mark.parametrize("rcode", ["SERVFAIL", "REFUSED"])
def test_the_next_server_is_tried_after_an_error(rcode):
    net, _, client = make(roots=["203.0.113.2", ROOT])
    net.fixed["203.0.113.2"] = Reply(rcode=rcode)
    assert values(client.resolve("www.example.com", "A")) == ["192.0.2.80"]


def test_all_servers_down_is_servfail_and_is_not_cached():
    net, _, client = make()
    net.down.add(EXAMPLE)
    assert client.resolve("www.example.com", "A") == Answer("SERVFAIL", [])
    net.down.clear()
    assert values(client.resolve("www.example.com", "A")) == ["192.0.2.80"]


def test_glue_outside_the_zone_is_ignored():
    net, _, client = make()
    net.fixed[COM] = Reply(
        authority=[Record("trap.com", "NS", 3600, "ns.shop.org")],
        additional=[Record("ns.shop.org", "A", 3600, "203.0.113.66"), Record("shop.org", "A", 3600, "203.0.113.66")],
    )
    client.resolve("www.trap.com", "A")
    assert "203.0.113.66" not in [server for server, _, _ in net.log]
    net.fixed.clear()
    assert values(client.resolve("shop.org", "A")) == ["198.51.100.10"]


@pytest.mark.parametrize("zone", ["com", "", "example.org", "ww.example.com"])
def test_a_referral_that_makes_no_progress(zone):
    net, _, client = make()
    net.fixed[COM] = Reply(authority=[Record(zone, "NS", 60, "ns1.example.com")],
                           additional=[Record("ns1.example.com", "A", 60, EXAMPLE)])
    assert client.resolve("www.example.com", "A") == Answer("SERVFAIL", [])
    assert len(net.log) == 2


def test_name_servers_that_need_each_other_do_not_hang():
    net, _, client = make()
    assert client.resolve("www.a-loop.com", "A") == Answer("SERVFAIL", [])
    assert len(net.log) <= 50
    assert values(client.resolve("www.example.com", "A")) == ["192.0.2.80"], "each call has its own budget"


# ---- aliases ---------------------------------------------------------------------------

def test_an_alias_to_another_zone():
    _, _, client = make()
    assert client.resolve("store.example.com", "A").records == [
        Record("store.example.com", "CNAME", 120, "shop.org"),
        Record("shop.org", "A", 600, "198.51.100.10"),
    ]


def test_a_chain_in_one_reply_needs_no_more_queries():
    net, _, client = make()
    assert values(client.resolve("blog.example.com", "A")) == ["www.example.com", "192.0.2.80"]
    assert len(net.log) == 3


def test_asking_for_the_alias_itself():
    _, _, client = make()
    assert values(client.resolve("store.example.com", "CNAME")) == ["shop.org"]


def test_an_alias_to_nothing():
    _, _, client = make()
    assert client.resolve("old.example.com", "A") == Answer(
        "NXDOMAIN", [Record("old.example.com", "CNAME", 120, "gone.example.com")]
    )


def test_an_alias_loop():
    _, _, client = make()
    assert client.resolve("ping.example.com", "A") == Answer("SERVFAIL", [])


def test_a_cached_alias_serves_every_type():
    net, _, client = make()
    client.resolve("store.example.com", "A")
    before = len(net.log)
    assert client.resolve("store.example.com", "AAAA").records[0].type == "CNAME"
    asked = [name for _, name, _ in net.log[before:]]
    assert asked == ["shop.org"]


# ---- cache -----------------------------------------------------------------------------

def test_the_ttl_counts_down_and_then_expires():
    net, clock, client = make()
    client.resolve("www.example.com", "A")
    clock.now += 100
    assert client.resolve("www.example.com", "A").records[0].ttl == 200
    clock.now += 199
    assert client.resolve("www.example.com", "A").records[0].ttl == 1
    assert len(net.log) == 3
    clock.now += 1
    assert client.resolve("www.example.com", "A").records[0].ttl == 300
    assert [server for server, _, _ in net.log[3:]] == [EXAMPLE], "the referrals are still known"


def test_a_second_name_starts_at_the_closest_zone():
    net, _, client = make()
    client.resolve("www.example.com", "A")
    client.resolve("mail.example.com", "A")
    client.resolve("other.com", "A")
    assert [server for server, _, _ in net.log[3:]] == [EXAMPLE, COM]


def test_referrals_expire_too():
    net, clock, client = make()
    client.resolve("www.example.com", "A")
    clock.now += 3600
    client.resolve("www.example.com", "A")
    assert [server for server, _, _ in net.log[3:]] == [COM, EXAMPLE], "example.com lasts 3600 s, com 172800 s"


def test_negative_answers_are_cached_for_their_own_time():
    net, clock, client = make()
    client.resolve("nope.example.com", "A")
    clock.now += 29
    assert client.resolve("nope.example.com", "A") == Answer("NXDOMAIN", [])
    assert len(net.log) == 3
    clock.now += 1
    client.resolve("nope.example.com", "A")
    assert len(net.log) == 4


def test_no_such_type_does_not_hide_the_other_types():
    net, _, client = make()
    client.resolve("www.example.com", "AAAA")
    assert values(client.resolve("www.example.com", "A")) == ["192.0.2.80"]
    client.resolve("www.example.com", "AAAA")
    assert len(net.log) == 4


def test_the_smallest_ttl_of_a_set_rules():
    net, clock, client = make()
    client.resolve("example.com", "MX")
    clock.now += 60
    client.resolve("example.com", "MX")
    assert len(net.log) == 4


def test_the_records_of_a_reply_are_not_changed():
    record = Record("www.example.com", "A", 300, "192.0.2.80")
    assert replace(record, ttl=1).ttl == 1 and record.ttl == 300
