from rules import Finding, Rule, dead


def test_a_block_that_does_nothing():
    rules = [
        Rule("web", "allow", "0.0.0.0/0", range(443, 444), "tcp"),
        Rule("bad guys", "deny", "203.0.113.0/24", range(443, 444), "tcp"),
    ]
    assert dead(rules) == [Finding("bad guys", "web", "ignored")]
