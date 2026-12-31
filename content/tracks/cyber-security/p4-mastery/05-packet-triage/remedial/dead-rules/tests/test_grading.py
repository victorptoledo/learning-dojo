import pytest

from rules import Finding, Rule, covers, dead, open_to_all

ALL = range(0, 65_536)


def rule(source="0.0.0.0/0", ports=ALL, protocol="any", action="allow", name="r"):
    return Rule(name, action, source, ports, protocol)


def test_networks():
    assert covers(rule("10.0.0.0/8"), rule("10.1.0.0/16"))
    assert covers(rule("10.0.0.0/8"), rule("10.0.0.0/8"))
    assert not covers(rule("10.1.0.0/16"), rule("10.0.0.0/8"))
    assert not covers(rule("10.0.0.0/8"), rule("11.0.0.0/16"))
    assert not covers(rule("0.0.0.0/0"), rule("::/0"))
    assert covers(rule("::/0"), rule("2001:db8::/32"))


def test_ports_and_protocols():
    assert covers(rule(ports=range(80, 90)), rule(ports=range(80, 90)))
    assert covers(rule(ports=range(80, 90)), rule(ports=range(85, 86)))
    assert not covers(rule(ports=range(80, 90)), rule(ports=range(85, 91)))
    assert not covers(rule(ports=range(80, 90)), rule(ports=range(79, 81)))
    assert covers(rule(protocol="any"), rule(protocol="udp"))
    assert covers(rule(protocol="tcp"), rule(protocol="tcp"))
    assert not covers(rule(protocol="tcp"), rule(protocol="any"))
    assert not covers(rule(protocol="tcp"), rule(protocol="udp"))


def test_dead_rules():
    rules = [
        rule("10.0.0.0/8", name="office"),
        rule("10.9.0.0/16", action="deny", name="guests"),
        rule("10.9.9.0/24", name="printer"),
        rule("192.0.2.0/24", ports=range(22, 23), action="deny", name="ssh"),
        rule("192.0.2.0/24", ports=range(22, 24), action="deny", name="ssh and telnet"),
        rule("192.0.2.7/32", ports=range(22, 23), protocol="tcp", action="deny", name="old"),
    ]
    assert dead(rules) == [
        Finding("guests", "office", "ignored"),
        Finding("printer", "office", "useless"),
        Finding("old", "ssh", "useless"),
    ]
    assert dead([]) == []


def test_two_halves_are_not_seen():
    rules = [rule("0.0.0.0/1", name="low"), rule("128.0.0.0/1", name="high"), rule("0.0.0.0/0", name="all")]
    assert dead(rules) == []


def test_open_to_all():
    https = range(443, 444)
    assert open_to_all([rule(ports=https, protocol="tcp")], 443, "tcp")
    assert not open_to_all([rule(ports=https, protocol="tcp")], 443, "udp")
    assert not open_to_all([rule(ports=https, protocol="tcp")], 80, "tcp")
    assert not open_to_all([], 443, "tcp")


def test_the_first_rule_for_everybody_decides():
    some = rule("203.0.113.0/24", action="deny")
    assert open_to_all([some, rule()], 22, "tcp")
    assert not open_to_all([rule("10.0.0.0/8"), rule(action="deny"), rule()], 22, "tcp")
    assert open_to_all([rule("::/0", action="deny"), rule()], 22, "tcp")


def test_rules_without_sense():
    empty, nonsense = rule(ports=range(5, 5)), rule("10.0.0.5/8")
    for wrong in (empty, nonsense, rule("office")):
        with pytest.raises(ValueError):
            covers(rule(), wrong)
        with pytest.raises(ValueError):
            dead([wrong])
        with pytest.raises(ValueError):
            open_to_all([rule(), wrong], 80, "tcp")
