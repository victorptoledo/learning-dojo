from bill import Label, Saving, labels, plan

SERIES = [{"__name__": "requests", "route": route, "user": str(user)} for route in ("/", "/pay") for user in range(100)]


def test_the_user():
    assert labels(SERIES, "requests") == [Label("user", 100, 2), Label("route", 2, 100)]
    assert plan(SERIES, {"requests": {"route"}}) == [Saving("requests", ("user",), 198)]
