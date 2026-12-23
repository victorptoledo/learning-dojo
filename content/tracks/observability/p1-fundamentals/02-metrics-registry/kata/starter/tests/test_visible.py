from metrics import Registry


def test_the_example_of_the_readme():
    registry = Registry()
    paid = registry.counter("payments_total", "Payments made.", ["provider"])
    paid.labels(provider="acme").inc()
    assert 'payments_total{provider="acme"} 1' in registry.render()
