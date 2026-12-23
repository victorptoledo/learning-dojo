import pytest
from metrics import Registry


@pytest.fixture
def registry():
    return Registry()


def body(registry):
    """The rendered lines without comments."""
    return [row for row in registry.render().splitlines() if not row.startswith("#")]


def test_an_empty_registry_renders_nothing(registry):
    assert registry.render() == ""


def test_the_whole_text_of_two_metrics(registry):
    registry.gauge("queue_messages", "Messages waiting.").set(7)
    paid = registry.counter("payments_total", "Payments made.", ["provider", "currency"])
    paid.labels(currency="eur", provider="zeta").inc(2.5)
    paid.labels(provider="acme", currency="usd").inc()
    assert registry.render() == (
        "# HELP payments_total Payments made.\n"
        "# TYPE payments_total counter\n"
        'payments_total{provider="acme",currency="usd"} 1\n'
        'payments_total{provider="zeta",currency="eur"} 2.5\n'
        "# HELP queue_messages Messages waiting.\n"
        "# TYPE queue_messages gauge\n"
        "queue_messages 7\n"
    )


def test_a_metric_without_labels_starts_at_zero(registry):
    registry.counter("errors_total", "Errors.")
    assert body(registry) == ["errors_total 0"]


def test_a_metric_with_labels_starts_with_no_series(registry):
    registry.counter("errors_total", "Errors.", ["kind"])
    assert body(registry) == []


def test_a_counter_never_goes_down(registry):
    errors = registry.counter("errors_total", "Errors.")
    with pytest.raises(ValueError):
        errors.inc(-1)
    assert body(registry) == ["errors_total 0"]


def test_a_gauge_goes_both_ways(registry):
    level = registry.gauge("level", "Level.")
    level.set(10)
    level.inc(0.5)
    level.dec(4)
    assert body(registry) == ["level 6.5"]


def test_histogram_buckets_are_cumulative_and_include_their_bound(registry):
    took = registry.histogram("took_seconds", "Time.", [0.1, 0.5, 1], ["route"])
    for value in (0.1, 0.25, 0.5, 3):
        took.labels(route="/pay").observe(value)
    assert body(registry) == [
        'took_seconds_bucket{route="/pay",le="0.1"} 1',
        'took_seconds_bucket{route="/pay",le="0.5"} 3',
        'took_seconds_bucket{route="/pay",le="1"} 3',
        'took_seconds_bucket{route="/pay",le="+Inf"} 4',
        'took_seconds_sum{route="/pay"} 3.85',
        'took_seconds_count{route="/pay"} 4',
    ]


def test_histogram_without_labels(registry):
    registry.histogram("size_bytes", "Size.", [10]).observe(4)
    assert body(registry) == [
        'size_bytes_bucket{le="10"} 1',
        'size_bytes_bucket{le="+Inf"} 1',
        "size_bytes_sum 4",
        "size_bytes_count 1",
    ]


def test_escapes_in_values_and_help(registry):
    seen = registry.counter("seen_total", 'A "quoted" help\nwith C:\\dir.', ["path"])
    seen.labels(path='C:\\new "x"\n').inc()
    text = registry.render()
    assert '# HELP seen_total A "quoted" help\\nwith C:\\\\dir.\n' in text
    assert 'seen_total{path="C:\\\\new \\"x\\"\\n"} 1\n' in text


def test_values_that_are_not_text_name_the_same_series(registry):
    seen = registry.counter("seen_total", "Seen.", ["code"])
    seen.labels(code=200).inc()
    seen.labels(code="200").inc()
    assert body(registry) == ['seen_total{code="200"} 2']


def test_wrong_labels_are_refused(registry):
    seen = registry.counter("seen_total", "Seen.", ["code", "route"])
    for values in ({}, {"code": 1}, {"code": 1, "route": "/", "user": 3}):
        with pytest.raises(ValueError):
            seen.labels(**values)


def test_new_series_over_the_limit_share_one_overflow_series(registry):
    seen = registry.counter("seen_total", "Seen.", ["user", "code"], max_series=2)
    for user in ("ana", "bo", "cy", "di", "ana"):
        seen.labels(user=user, code=200).inc()
    assert body(registry) == [
        'seen_total{user="__overflow__",code="__overflow__"} 2',
        'seen_total{user="ana",code="200"} 2',
        'seen_total{user="bo",code="200"} 1',
    ]


@pytest.mark.parametrize("name", ["9lives_total", "a-b_total", "", "with space_total"])
def test_bad_names_are_refused(registry, name):
    with pytest.raises(ValueError):
        registry.counter(name, "Help.")


def test_a_counter_name_ends_in_total(registry):
    with pytest.raises(ValueError):
        registry.counter("requests", "Requests.")


def test_a_name_is_registered_once(registry):
    registry.counter("seen_total", "Seen.")
    with pytest.raises(ValueError):
        registry.gauge("seen_total", "Seen.")


def test_reserved_label_names_are_refused(registry):
    with pytest.raises(ValueError):
        registry.gauge("a", "A.", ["__name__"])
    with pytest.raises(ValueError):
        registry.histogram("b", "B.", [1], ["le"])


@pytest.mark.parametrize("buckets", [[], [1, 1], [2, 1]])
def test_bad_buckets_are_refused(registry, buckets):
    with pytest.raises(ValueError):
        registry.histogram("a", "A.", buckets)
