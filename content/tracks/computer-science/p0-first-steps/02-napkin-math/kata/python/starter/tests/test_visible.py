from latency import bottleneck, cost_ns, human


def test_two_hundred_queries():
    plan = [("dc_round_trip", 200), ("ram", 5_000)]
    assert cost_ns(plan) == 100_500_000
    assert human(cost_ns(plan)) == "100 ms"
    assert bottleneck(plan)[0] == "dc_round_trip"


def test_microseconds():
    assert human(1500) == "1.5 µs"
