"""Stage 4 contract: a trace per question, with spans, durations, costs and errors."""

import json

import pytest

from assistant import (
    Assistant,
    Budget,
    BudgetExceeded,
    Cache,
    Tracer,
    cost_by_tenant,
    latency,
    percentile,
)

CHUNKS = [
    ("refunds#1", "Refunds take 5 days."),
    ("shipping#1", "Parcels ship in 48 hours."),
]
GOOD = json.dumps({"answer": "Refunds take 5 days.", "citations": ["refunds#1"]})


class Clock:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


def setup(replies=None, limits=None):
    clock = Clock()
    replies = list(replies or [GOOD] * 10)

    def model(prompt):
        clock.t += 0.8
        return replies.pop(0)

    def retriever(question):
        clock.t += 0.05
        return CHUNKS

    tracer = Tracer(clock)
    assistant = Assistant(
        {"large": model, "small": model},
        retriever,
        Budget(limits or {"acme": 1.0, "globex": 1.0}),
        Cache(clock),
        tracer=tracer,
    )
    return assistant, tracer, clock


def test_percentile_is_nearest_rank():
    assert percentile([], 50) is None
    assert percentile([5, 1, 3], 50) == 3
    assert percentile([1, 2, 3, 4], 50) == 2
    assert percentile(list(range(1, 101)), 95) == 95
    assert percentile([7], 99) == 7


def test_one_question_is_one_trace_with_three_spans():
    assistant, tracer, _ = setup()
    assistant.ask("acme", "How long is a refund?")
    spans = tracer.export()
    assert [
        (s["name"], s["span_id"], s["parent_id"], s["trace_id"]) for s in spans
    ] == [
        ("ask", "s1", None, "t1"),
        ("retrieve", "s2", "s1", "t1"),
        ("model", "s3", "s1", "t1"),
    ]
    assert [s["duration"] for s in spans] == [0.85, 0.05, 0.8]
    assert spans[1]["attrs"] == {"chunks": 2}


def test_spans_carry_tokens_cost_and_outcome():
    assistant, tracer, _ = setup()
    answer = assistant.ask("acme", "How long is a refund?")
    root, _, model = tracer.export()
    assert root["attrs"] == {
        "tenant": "acme",
        "cached": False,
        "status": "ok",
        "cost": answer.cost,
        "model": "large",
    }
    assert model["attrs"]["model"] == "large"
    assert model["attrs"]["cost"] == answer.cost
    assert model["attrs"]["tokens_out"] == -(-len(GOOD) // 4)


def test_a_repair_is_a_second_model_span():
    assistant, tracer, _ = setup(["oops", GOOD])
    assistant.ask("acme", "How long?")
    assert [s["name"] for s in tracer.export()] == ["ask", "retrieve", "model", "model"]
    assert tracer.export()[0]["attrs"]["status"] == "repaired"


def test_a_cache_hit_is_a_short_trace():
    assistant, tracer, _ = setup()
    assistant.ask("acme", "How long?")
    assistant.ask("acme", "How long?")
    second = [s for s in tracer.export() if s["trace_id"] == "t2"]
    assert [s["name"] for s in second] == ["ask"]
    assert second[0]["attrs"]["cached"] is True
    assert second[0]["duration"] == 0.0


def test_an_error_marks_the_span_and_still_ends_it():
    assistant, tracer, _ = setup(limits={"acme": 0.0001})
    assistant.budget.spend("acme", 0.0001)
    with pytest.raises(BudgetExceeded):
        assistant.ask("acme", "How long?")
    (root,) = tracer.export()
    assert root["status"] == "error"
    assert root["attrs"]["error"] == "BudgetExceeded"
    assert root["duration"] == 0.0


def test_latency_and_cost_summaries():
    assistant, tracer, clock = setup()
    assistant.ask("acme", "one")
    assistant.ask("globex", "two")
    clock.t += 0
    assistant.ask("acme", "three")
    assert latency(tracer.spans, "model") == {50: 0.8, 95: 0.8}
    assert latency(tracer.spans, "ask", ps=(50,)) == {50: 0.85}
    costs = cost_by_tenant(tracer.spans)
    asks = [s for s in tracer.spans if s.name == "ask"]
    assert costs == {
        "acme": round(asks[0].attrs["cost"] + asks[2].attrs["cost"], 6),
        "globex": asks[1].attrs["cost"],
    }
