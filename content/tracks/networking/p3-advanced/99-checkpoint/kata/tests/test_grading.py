from dataclasses import replace

import pytest
from cloud import ALL, ANY, cloud

from reach import Rule, Verdict, audit, explain, route


def with_subnet(name, **changes):
    network = cloud()
    network.subnets[name] = replace(network.subnets[name], **changes)
    return network


def with_host(name, **changes):
    network = cloud()
    network.hosts[name] = replace(network.hosts[name], **changes)
    return network


def failed(network, src="app", dst="db", port=5432):
    verdict = explain(network, src, dst, port)
    assert not verdict.ok
    return verdict.step, verdict.symptom


def test_route_without_a_match():
    assert route(cloud().subnets["data"], "203.0.113.9") is None


def test_the_source_group():
    assert failed(with_host("app", group_out=[Rule(ANY, 443, 443)])) == ("source group", "timeout")


def test_the_source_acl():
    acl = [Rule("10.0.3.0/24", 5432, 5432, allow=False), ALL]
    assert failed(with_subnet("apps", acl_out=acl)) == ("source acl out", "timeout")


def test_the_first_acl_match_decides():
    acl = [Rule("10.0.3.0/24", 5432, 5432), Rule(ANY, 0, 65535, allow=False)]
    assert explain(with_subnet("apps", acl_out=acl), "app", "db", 5432).ok
    assert failed(with_subnet("apps", acl_out=list(reversed(acl))))[0] == "source acl out"
    assert failed(with_subnet("apps", acl_out=[]))[0] == "source acl out"


def test_a_route_that_does_not_lead_there():
    routes = {"10.0.0.0/16": "local", "10.0.3.0/24": "blackhole"}
    assert failed(with_subnet("apps", routes=routes)) == ("source route", "timeout")
    assert failed(with_subnet("apps", routes={"0.0.0.0/0": "nat"}))[0] == "source route"


def test_the_target_acl_and_group():
    assert failed(with_subnet("data", acl_in=[Rule("10.0.1.0/24", 0, 65535)])) == ("target acl in", "timeout")
    assert failed(with_host("db", group_in=[Rule("10.0.1.0/24", 5432, 5432)])) == ("target group", "timeout")


@pytest.mark.parametrize("listening", [{}, {5433: "0.0.0.0"}, {5432: "127.0.0.1"}, {5432: "10.0.3.99"}])
def test_refused_is_an_answer(listening):
    assert failed(with_host("db", listening=listening)) == ("listening", "refused")


def test_bound_to_its_own_address():
    assert explain(with_host("db", listening={5432: "10.0.3.10"}), "app", "db", 5432).ok


def test_the_forgotten_reply_ports():
    acl = [Rule("10.0.2.0/24", 5432, 5432)]
    assert failed(with_subnet("data", acl_out=acl)) == ("return acl out", "timeout")
    assert failed(with_subnet("data", acl_out=[Rule("10.0.2.0/24", 32768, 60999)]))[0] == "return acl out"
    assert failed(with_subnet("apps", acl_in=[Rule(ANY, 443, 443)]))[0] == "return acl in"


def test_two_rules_may_cover_the_reply_ports_together():
    acl = [Rule(ANY, 40000, 65535), Rule("10.0.0.0/16", 1024, 39999)]
    assert explain(with_subnet("data", acl_out=acl), "app", "db", 5432).ok
    gap = [Rule(ANY, 40001, 65535), Rule("10.0.0.0/16", 1024, 39999)]
    assert failed(with_subnet("data", acl_out=gap))[0] == "return acl out"


def test_a_deny_in_the_middle_of_the_reply_ports():
    acl = [Rule(ANY, 3389, 3389, allow=False), ALL]
    assert failed(with_subnet("data", acl_out=acl))[0] == "return acl out"
    harmless = [ALL, Rule(ANY, 3389, 3389, allow=False)]
    assert explain(with_subnet("data", acl_out=harmless), "app", "db", 5432).ok
    for_others = [Rule("192.168.0.0/16", 3389, 3389, allow=False), ALL]
    assert explain(with_subnet("data", acl_out=for_others), "app", "db", 5432).ok


def test_the_return_route():
    assert failed(with_subnet("data", routes={"10.0.3.0/24": "local"})) == ("return route", "timeout")


def test_the_order_of_the_steps():
    network = with_subnet("data", acl_in=[], acl_out=[], routes={})
    network.hosts["db"] = replace(network.hosts["db"], group_in=[], listening={})
    assert failed(network)[0] == "target acl in"
    network.subnets["data"] = replace(network.subnets["data"], acl_in=[ALL])
    assert failed(network)[0] == "target group"
    network.hosts["db"] = replace(network.hosts["db"], group_in=[ALL])
    assert failed(network)[0] == "listening"


def test_acls_do_not_guard_neighbours():
    network = with_subnet("apps", acl_in=[], acl_out=[])
    assert explain(network, "app", "worker", 9000).ok
    network.hosts["worker"] = replace(network.hosts["worker"], group_in=[])
    assert failed(network, "app", "worker", 9000) == ("target group", "timeout")


def test_to_the_internet():
    assert explain(cloud(), "app", "203.0.113.9", 443).ok, "through the NAT"
    assert explain(cloud(), "web", "203.0.113.9", 443).ok, "with its public address"
    assert failed(with_host("web", public_ip=None), "web", "203.0.113.9", 443) == ("source route", "timeout")
    assert failed(with_subnet("data", acl_out=[ALL]), "db", "203.0.113.9", 443) == ("source route", "timeout")


def test_replies_from_the_internet_cross_the_acl_too():
    acl = [Rule("10.0.0.0/16", 0, 65535)]
    assert failed(with_subnet("apps", acl_in=acl), "app", "203.0.113.9", 443) == ("return acl in", "timeout")


def test_audit():
    expected = [
        ("app", "db", 5432, True), ("web", "db", 5432, False), ("app", "db", 22, True),
        ("app", "worker", 9000, False), ("db", "203.0.113.9", 443, False),
    ]
    assert audit(cloud(), expected) == [
        "app -> db:22 blocked at target group",
        "app -> worker:9000 is open",
    ]
    assert audit(cloud(), []) == []


def test_verdicts_compare_by_value():
    assert Verdict(True, "ok", "connected") == Verdict(True, "ok", "connected")
