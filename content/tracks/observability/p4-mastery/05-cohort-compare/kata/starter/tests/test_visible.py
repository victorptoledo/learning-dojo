from compare import compare, label


def test_a_bucket():
    assert label(12, [10, 50]) == "10-50"


def test_the_provider_stands_out():
    events = [{"ok": False, "provider": "acme"}] * 5 + [{"ok": True, "provider": "zeta"}] * 5
    findings = compare(events, lambda event: not event["ok"], ignore=["ok"])
    assert (findings[0].key, findings[0].value) == ("provider", "acme")
