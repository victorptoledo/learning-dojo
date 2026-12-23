from dataclasses import replace

from campus import DB, LOCAL, WEB, campus

from change import Config, Flow, Host, Path, Router, Rule, Static, problems, review, trace, works


def edit(name, **changes):
    config = campus()
    config.routers[name] = replace(config.routers[name], **changes)
    return config


# ---- problems --------------------------------------------------------------------------

def test_duplicates_and_masks():
    config = campus()
    config.hosts["spy"] = Host("lan", "10.1.0.20/24", "10.1.0.1")
    config.hosts["odd"] = Host("servers", "10.2.0.50/16", "10.2.0.1")
    assert problems(config) == ["duplicate address 10.1.0.20 on lan", "mismatched prefix on servers"]


def test_overlapping_links():
    config = campus()
    config.routers["branch"] = Router({"shop": "10.1.0.129/25", "attic": "10.1.0.200/29"})
    assert problems(config) == ["overlap: attic and lan", "overlap: attic and shop", "overlap: lan and shop"]


def test_next_hops():
    config = edit("office", routes=[Static("0.0.0.0/0", "10.9.9.9"), Static("10.2.0.0/16", "10.0.1.1")])
    assert problems(config) == ["office: next hop 10.0.1.1 is itself", "office: next hop 10.9.9.9 is not on any link"]


# ---- trace -----------------------------------------------------------------------------

def test_neighbours_need_no_router():
    assert trace(campus(), LOCAL) == Path("delivered", [])


def test_the_floating_route_takes_over():
    assert trace(campus(), WEB, {"office-core1"}) == Path("delivered", ["office", "core2", "dc"])
    assert works(campus(), WEB, {"office-core1"})


def without_the_cross_routes():
    return edit("core1", routes=[Static("10.1.0.0/24", "10.0.1.1"), Static("10.2.0.0/24", "10.0.3.2")])


def test_the_cores_cover_for_each_other():
    assert trace(campus(), WEB, {"core1-dc"}) == Path("delivered", ["office", "core1", "core2", "dc"])


def test_a_static_route_does_not_see_a_failure_further_away():
    config = without_the_cross_routes()
    assert trace(config, WEB, {"core1-dc"}) == Path("no route", ["office", "core1"])
    assert trace(config, WEB, {"office-core1"}).outcome == "delivered"
    assert not works(config, WEB, {"office-core1"}), "the reply still goes to core1"


def test_the_links_of_the_hosts():
    assert trace(campus(), WEB, {"lan"}) == Path("unreachable", [])
    assert trace(campus(), WEB, {"servers"}) == Path("loop", ["office", "core1", "dc"]), "dc falls back to its default"


def test_a_gateway_that_is_not_there():
    config = campus()
    config.hosts["laptop"] = Host("lan", "10.1.0.20/24", "10.1.0.99")
    assert trace(config, WEB) == Path("unreachable", [])


def test_loop():
    config = edit("core1", routes=[Static("0.0.0.0/0", "10.0.1.1")])
    assert trace(config, WEB) == Path("loop", ["office", "core1"])


def test_the_first_rule_decides_and_no_match_permits():
    config = edit("dc", acl=[Rule("permit", "10.1.0.0/24", "10.2.0.0/24", 443), Rule("deny", "10.1.0.0/24", "10.2.0.0/24")])
    assert trace(config, WEB).outcome == "delivered"
    assert trace(config, DB) == Path("denied", ["office", "core1", "dc"])


def test_the_reply_has_no_service_port():
    back = "10.2.0.0/24", "10.1.0.0/24"
    assert works(edit("dc", acl=[Rule("deny", *back, 443)]), WEB)
    blocked = edit("dc", acl=[Rule("deny", *back)])
    assert trace(blocked, WEB).outcome == "delivered"
    assert not works(blocked, WEB)


def test_how_a_route_is_chosen():
    routes = [Static("10.2.0.0/16", "10.0.2.2", 1), Static("10.2.0.0/24", "10.0.1.2", 200)]
    assert trace(edit("office", routes=routes), WEB).routers[1] == "core1", "the longest prefix, then the metric"
    routes = [Static("10.2.0.0/24", "10.0.2.2", 5), Static("10.2.0.0/24", "10.0.1.2", 5)]
    assert trace(edit("office", routes=routes), WEB).routers[1] == "core1", "a tie goes to the lowest next hop"
    routes = [Static("10.2.0.0/24", "10.0.3.1", 0)]
    assert trace(edit("dc", routes=routes), WEB).outcome == "delivered", "connected beats static"


# ---- review ----------------------------------------------------------------------------

def test_a_broken_flow_is_rejected():
    after = edit("core1", acl=[Rule("deny", "10.1.0.0/24", "10.2.0.0/24", 5432)])
    result = review(campus(), after, [WEB, DB, LOCAL])
    assert (result.verdict, result.broken, result.moved, result.fragile) == ("reject", [DB], [], [])


def test_and_the_way_back_is_a_fix():
    before = edit("core1", acl=[Rule("deny", "10.1.0.0/24", "10.2.0.0/24", 5432)])
    result = review(before, campus(), [WEB, DB])
    assert (result.verdict, result.fixed, result.broken) == ("approve", [DB], [])


def test_a_new_problem_is_rejected_but_an_old_one_is_not_blamed():
    bad = Static("172.16.0.0/12", "10.9.9.9")
    after = campus()
    after.routers["office"] = replace(after.routers["office"], routes=[*after.routers["office"].routes, bad])
    assert review(campus(), after, [WEB]).problems == ["office: next hop 10.9.9.9 is not on any link"]
    assert review(campus(), after, [WEB]).verdict == "reject"
    assert review(after, after, [WEB]).verdict == "approve"


def test_traffic_that_moves_needs_a_person():
    routes = [Static("0.0.0.0/0", "10.0.2.2", 1), Static("0.0.0.0/0", "10.0.1.2", 200)]
    result = review(campus(), edit("office", routes=routes), [WEB, LOCAL])
    assert (result.verdict, result.moved, result.broken, result.fragile) == ("needs review", [WEB], [], [])


def test_removing_the_backup_shows_only_under_failure():
    after = edit("office", routes=[Static("0.0.0.0/0", "10.0.1.2")])
    result = review(campus(), after, [WEB, LOCAL, DB])
    assert (result.verdict, result.broken, result.moved) == ("needs review", [], [])
    assert result.fragile == [("office-core1", WEB), ("office-core1", DB)]


def test_a_weakness_that_was_already_there_is_not_reported():
    weak = without_the_cross_routes()
    assert not works(weak, WEB, {"core1-dc"})
    assert review(weak, weak, [WEB]).fragile == []
    assert review(campus(), weak, [WEB]).fragile == [("core1-dc", WEB), ("office-core1", WEB)]


def test_flows_that_never_worked():
    config = campus()
    config.hosts["island"] = Host("nowhere", "10.5.0.2/24", "10.5.0.1")
    result = review(config, config, [Flow("laptop", "island", 80)])
    assert (result.verdict, result.broken, result.fixed) == ("approve", [], [])


def test_configs_compare_by_value():
    assert campus() == campus() and isinstance(campus(), Config)
