import random

import pytest
from sampler import TailSampler, baseline, errors, estimate, fraction, having, slower_than


def tid(share, serial=0):
    """A trace ID whose fraction is about `share`."""
    return f"{serial:019x}{int(share * 16**13):013x}"


def span(trace_id, name="a", start=0.0, end=0.1, status="OK", **more):
    fields = {"trace_id": trace_id, "span_id": name, "start": start, "end": end, "status": status}
    return {**fields, **more}


class Lab:
    def __init__(self, *policies, **settings):
        self.out = []
        self.sampler = TailSampler(
            list(policies), 10, lambda spans, weight: self.out.append((list(spans), weight)), **settings
        )

    def names(self):
        return ["".join(s["span_id"] for s in spans) for spans, _ in self.out]


def test_fraction_uses_only_the_last_digits():
    assert fraction("f" * 19 + "0" * 13) == 0
    assert fraction("0" * 19 + "8" + "0" * 12) == 0.5
    assert fraction("f" * 32) < 1


def test_policies():
    trace = [span("t", start=5, end=6, tier="gold"), span("t", start=4, end=5, status="ERROR")]
    fine = [span("t")]
    assert [errors()(trace), errors()(fine)] == [1, 0]
    assert [slower_than(2)(trace), slower_than(2.1)(trace)] == [1, 0]
    assert having("tier", "gold", 0.5)(trace) == 0.5
    assert having("tier", "gold")(fine) == 0
    assert having("tier", None)(fine) == 0
    assert baseline(0.1)(fine) == 0.1


def test_nothing_is_decided_before_the_wait():
    lab = Lab(baseline(1))
    lab.sampler.add(span(tid(0.5)), now=100)
    lab.sampler.tick(109.9)
    assert lab.out == []
    lab.sampler.tick(110)
    assert lab.names() == ["a"]


def test_the_wait_starts_with_the_first_span():
    lab = Lab(baseline(1))
    lab.sampler.add(span(tid(0.5), "a"), now=0)
    lab.sampler.add(span(tid(0.5), "b"), now=9)
    lab.sampler.tick(10)
    assert lab.names() == ["ab"]


def test_adding_a_span_decides_older_traces():
    lab = Lab(baseline(1))
    lab.sampler.add(span(tid(0.5, 1), "a"), now=0)
    lab.sampler.add(span(tid(0.5, 2), "b"), now=30)
    assert lab.names() == ["a"]


def test_an_error_anywhere_keeps_the_whole_trace():
    lab = Lab(errors(), baseline(0.1))
    lab.sampler.add(span(tid(0.9), "a"), now=0)
    lab.sampler.add(span(tid(0.9), "b", status="ERROR"), now=1)
    lab.sampler.tick(20)
    assert lab.names() == ["ab"]
    assert lab.out[0][1] == 1


def test_the_baseline_is_consistent_and_strictly_below():
    lab = Lab(baseline(0.25))
    for serial, share in enumerate((0, 0.2, 0.25, 0.7)):
        lab.sampler.add(span(tid(share, serial), str(serial)), now=0)
    lab.sampler.tick(10)
    assert lab.names() == ["0", "1"]
    assert {weight for _, weight in lab.out} == {4}
    assert lab.sampler.stats == {"kept": 2, "dropped": 2, "early": 0}


def test_the_highest_probability_sets_the_weight():
    lab = Lab(baseline(0.1), having("tier", "gold", 0.5))
    lab.sampler.add(span(tid(0.05), tier="gold"), now=0)
    lab.sampler.flush()
    assert lab.out[0][1] == 2


def test_late_spans_follow_the_decision():
    lab = Lab(baseline(0.5))
    lab.sampler.add(span(tid(0.2), "a"), now=0)
    lab.sampler.add(span(tid(0.8), "x"), now=0)
    lab.sampler.tick(10)
    lab.sampler.add(span(tid(0.2), "b"), now=11)
    lab.sampler.add(span(tid(0.8), "y", status="ERROR"), now=11)
    lab.sampler.flush()
    assert lab.names() == ["a", "b"]
    assert [weight for _, weight in lab.out] == [2, 2]
    assert lab.sampler.stats["kept"] == 1


def test_a_forgotten_decision_starts_a_new_trace():
    lab = Lab(baseline(1), max_decisions=1)
    lab.sampler.add(span(tid(0.1, 1), "a"), now=0)
    lab.sampler.add(span(tid(0.1, 2), "b"), now=0)
    lab.sampler.tick(10)
    lab.sampler.add(span(tid(0.1, 1), "c"), now=11)
    assert lab.names() == ["a", "b"]
    lab.sampler.tick(21)
    assert lab.names() == ["a", "b", "c"]


def test_a_full_buffer_decides_the_oldest_early():
    lab = Lab(baseline(1), max_traces=2)
    lab.sampler.add(span(tid(0.1, 1), "a"), now=0)
    lab.sampler.add(span(tid(0.1, 2), "b"), now=1)
    lab.sampler.add(span(tid(0.1, 1), "c"), now=2)
    assert lab.out == [], "a span of a waiting trace needs no room"
    lab.sampler.add(span(tid(0.1, 3), "d"), now=3)
    assert lab.names() == ["ac"]
    assert lab.sampler.stats == {"kept": 1, "dropped": 0, "early": 1}


def test_flush_decides_everything_in_order():
    lab = Lab(baseline(1))
    for serial in (3, 1, 2):
        lab.sampler.add(span(tid(0.1, serial), str(serial)), now=0)
    lab.sampler.flush()
    assert lab.names() == ["3", "1", "2"]


def test_estimate_of_the_lesson():
    bad, good = [span("t", status="ERROR")], [span("t")]
    numbers = estimate([(bad, 1)] * 100 + [(good, 20)] * 50)
    assert numbers["traces"] == 1100
    assert numbers["error_ratio"] == pytest.approx(100 / 1100)
    assert estimate([]) == {"traces": 0, "error_ratio": 0}


def test_the_estimate_is_close_to_the_truth():
    dice = random.Random(7)
    lab = Lab(errors(), baseline(0.1))
    for serial in range(5000):
        status = "ERROR" if serial % 50 == 0 else "OK"
        lab.sampler.add(span(f"{dice.getrandbits(128):032x}", status=status), now=serial / 10)
    lab.sampler.flush()
    numbers = estimate(lab.out)
    assert len(lab.out) < 800
    assert numbers["traces"] == pytest.approx(5000, rel=0.15)
    assert numbers["error_ratio"] == pytest.approx(0.02, rel=0.2)
