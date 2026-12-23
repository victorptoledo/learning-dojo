from cloud import cloud

from reach import Verdict, explain, route


def test_the_app_reaches_the_database():
    assert explain(cloud(), "app", "db", 5432) == Verdict(True, "ok", "connected")


def test_the_longest_prefix_wins():
    assert route(cloud().subnets["public"], "10.0.2.9") == "local"
    assert route(cloud().subnets["public"], "203.0.113.9") == "internet"


def test_nothing_listens_there():
    assert explain(cloud(), "app", "db", 5433).ok is False
