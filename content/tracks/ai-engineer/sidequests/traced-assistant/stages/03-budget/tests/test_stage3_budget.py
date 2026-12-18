"""Stage 3 contract: token costs, a budget per tenant, a cheaper model near the limit, a cache."""

import json

import pytest

from assistant import Assistant, Budget, BudgetExceeded, Cache, cost_of, count_tokens

CHUNKS = [("refunds#1", "Refunds take 5 days.")]
GOOD = json.dumps({"answer": "Refunds take 5 days.", "citations": ["refunds#1"]})


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


class Model:
    def __init__(self, reply=GOOD):
        self.reply = reply
        self.calls = 0

    def __call__(self, prompt):
        self.calls += 1
        return self.reply


def make(limit=1.0, clock=None):
    models = {"large": Model(), "small": Model()}
    clock = clock or Clock()
    assistant = Assistant(
        models, lambda q: CHUNKS, Budget({"acme": limit}), Cache(clock, ttl=300)
    )
    return assistant, models, clock


def test_tokens_and_costs():
    assert count_tokens("") == 0
    assert count_tokens("abcd") == 1
    assert count_tokens("abcde") == 2
    assert cost_of("large", 1_000_000, 0) == 3.0
    assert cost_of("small", 1000, 2000) == 0.00275
    assert cost_of("large", 400, 100) == 0.0027


def test_the_budget_picks_the_model():
    budget = Budget({"acme": 10.0})
    assert budget.choose("acme") == "large"
    budget.spend("acme", 7.99)
    assert budget.choose("acme") == "large"
    budget.spend("acme", 0.01)
    assert budget.choose("acme") == "small"
    budget.spend("acme", 2.0)
    with pytest.raises(BudgetExceeded):
        budget.choose("acme")
    with pytest.raises(BudgetExceeded):
        budget.choose("unknown")


def test_an_answer_carries_its_model_and_cost():
    assistant, models, _ = make()
    answer = assistant.ask("acme", "How long is a refund?")
    assert (answer.status, answer.model, answer.cached) == ("ok", "large", False)
    prompt_tokens = count_tokens(_prompt("How long is a refund?"))
    assert answer.cost == cost_of("large", prompt_tokens, count_tokens(GOOD))
    assert assistant.budget.spent["acme"] == answer.cost
    assert models["large"].calls == 1


def _prompt(question):
    from assistant import build_prompt

    return build_prompt(question, CHUNKS)


def test_a_repair_costs_both_calls():
    assistant, models, _ = make()
    models["large"].reply = "not json"
    answer = assistant.ask("acme", "How long?")
    assert answer.status == "refused"
    assert models["large"].calls == 2
    assert answer.cost > cost_of(
        "large", count_tokens(_prompt("How long?")), count_tokens("not json")
    )


def test_near_the_limit_the_small_model_answers():
    assistant, models, _ = make(limit=0.01)
    assistant.budget.spend("acme", 0.0085)
    answer = assistant.ask("acme", "How long?")
    assert answer.model == "small"
    assert models["small"].calls == 1 and models["large"].calls == 0


def test_over_the_limit_nothing_is_called():
    assistant, models, _ = make(limit=0.001)
    assistant.budget.spend("acme", 0.001)
    with pytest.raises(BudgetExceeded):
        assistant.ask("acme", "How long?")
    assert models["large"].calls == models["small"].calls == 0


def test_the_cache_answers_the_same_question_for_free():
    assistant, models, clock = make()
    first = assistant.ask("acme", "How long is a refund?")
    clock.t = 299
    again = assistant.ask("acme", "  how LONG is a   refund? ")
    assert (again.text, again.cached, again.cost) == (first.text, True, 0.0)
    assert models["large"].calls == 1
    assert assistant.budget.spent["acme"] == first.cost


def test_cache_entries_expire_and_belong_to_a_tenant():
    clock = Clock()
    cache = Cache(clock, ttl=300)
    cache.put("acme", "q", "answer")
    assert cache.get("globex", "q") is None
    clock.t = 300
    assert cache.get("acme", "q") is None


def test_refusals_are_not_cached():
    assistant, models, _ = make()
    models["large"].reply = "nope"
    assistant.ask("acme", "How long?")
    models["large"].reply = GOOD
    assert assistant.ask("acme", "How long?").status == "ok"
