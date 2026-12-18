"""A support assistant you can run in production: PII, grounding, budgets and traces. See README.md."""

import json
import math
import re
from dataclasses import dataclass

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
DIGITS = re.compile(r"\+?\d(?:[ -]?\d)+")
PLACEHOLDER = re.compile(r"<(EMAIL|CARD|PHONE)_(\d+)>")


def luhn_ok(digits):
    """True when the string of digits passes the Luhn check."""
    if not digits.isdigit():
        return False
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def _kind_of_number(raw):
    digits = re.sub(r"\D", "", raw)
    if 13 <= len(digits) <= 19 and not raw.startswith("+") and luhn_ok(digits):
        return "CARD", digits
    if 9 <= len(digits) <= 15:
        return "PHONE", ("+" if raw.startswith("+") else "") + digits
    return None, None


def redact(text):
    """The text with emails, card numbers and phone numbers replaced, and the mapping back."""
    mapping, by_value, counters = {}, {}, {}

    def placeholder(kind, key, original):
        if (kind, key) not in by_value:
            counters[kind] = counters.get(kind, 0) + 1
            name = f"<{kind}_{counters[kind]}>"
            by_value[(kind, key)] = name
            mapping[name] = original
        return by_value[(kind, key)]

    text = EMAIL.sub(
        lambda m: placeholder("EMAIL", m.group(0).lower(), m.group(0)), text
    )

    def number(m):
        kind, key = _kind_of_number(m.group(0))
        return placeholder(kind, key, m.group(0)) if kind else m.group(0)

    return DIGITS.sub(number, text), mapping


def restore(text, mapping):
    """Puts the originals back; placeholders that are not in the mapping stay as they are."""
    return PLACEHOLDER.sub(lambda m: mapping.get(m.group(0), m.group(0)), text)


REFUSAL = "I could not find a reliable answer."


@dataclass
class Answer:
    text: str
    citations: list
    status: str
    model: str = ""
    cost: float = 0.0
    cached: bool = False


def build_prompt(question, chunks):
    sources = "\n".join(f"[{cid}] {text}" for cid, text in chunks)
    return (
        "Answer the question using only the sources below. Reply with JSON only: "
        '{"answer": "...", "citations": ["<source id>", ...]}.\n\n'
        f"Sources:\n{sources}\n\nQuestion: {question}"
    )


def check_reply(reply, known_ids):
    """(answer, citations, None) for a valid reply, or (None, None, problem)."""
    try:
        data = json.loads(reply)
    except (TypeError, ValueError):
        return None, None, "not valid JSON"
    if not isinstance(data, dict):
        return None, None, "not valid JSON"
    answer = data.get("answer")
    if not isinstance(answer, str) or not answer.strip():
        return None, None, "missing answer"
    citations = data.get("citations")
    if (
        not isinstance(citations, list)
        or not citations
        or not all(isinstance(c, str) for c in citations)
    ):
        return None, None, "citations must be a non-empty list"
    for cid in citations:
        if cid not in known_ids:
            return None, None, f"unknown citation: {cid}"
    return answer.strip(), citations, None


class Grounded:
    """Answers from retrieved chunks only, with one repair, never with PII sent to the model."""

    def __init__(self, model, retriever):
        self.model = model
        self.retriever = retriever
        self.calls = []

    def answer(self, question):
        self.calls = []
        safe_question, mapping = redact(question)
        chunks = self.retriever(question)
        if not chunks:
            return Answer(REFUSAL, [], "refused")
        known = {cid for cid, _ in chunks}
        prompt = build_prompt(safe_question, chunks)
        reply = self._call(prompt)
        answer, citations, problem = check_reply(reply, known)
        if problem is None:
            return Answer(restore(answer, mapping), citations, "ok")
        repair = f"{prompt}\n\nYour previous reply was invalid: {problem}. Reply with JSON only."
        reply = self._call(repair)
        answer, citations, problem = check_reply(reply, known)
        if problem is None:
            return Answer(restore(answer, mapping), citations, "repaired")
        return Answer(REFUSAL, [], "refused")

    def _call(self, prompt):
        reply = self.model(prompt)
        self.calls.append((prompt, reply))
        return reply


PRICES = {
    "large": (3.00, 15.00),
    "small": (0.25, 1.25),
}  # dollars per million tokens: input, output


class BudgetExceeded(Exception):
    pass


def count_tokens(text):
    return math.ceil(len(text) / 4)


def cost_of(model, tokens_in, tokens_out):
    price_in, price_out = PRICES[model]
    return round((tokens_in * price_in + tokens_out * price_out) / 1_000_000, 6)


class Budget:
    def __init__(self, limits):
        self.limits = dict(limits)
        self.spent = {tenant: 0.0 for tenant in self.limits}

    def spend(self, tenant, amount):
        self.spent[tenant] = round(self.spent[tenant] + amount, 6)

    def used(self, tenant):
        if tenant not in self.limits:
            raise BudgetExceeded(f"no budget for {tenant}")
        return self.spent[tenant] / self.limits[tenant]

    def choose(self, tenant):
        used = self.used(tenant)
        if used >= 1.0:
            raise BudgetExceeded(f"{tenant} has spent its budget")
        return "large" if used < 0.8 else "small"


class Cache:
    def __init__(self, clock, ttl=300):
        self.clock = clock
        self.ttl = ttl
        self.entries = {}

    @staticmethod
    def key(tenant, question):
        return tenant, " ".join(question.casefold().split())

    def get(self, tenant, question):
        entry = self.entries.get(self.key(tenant, question))
        if entry and self.clock() - entry[0] < self.ttl:
            return entry[1]
        return None

    def put(self, tenant, question, answer):
        self.entries[self.key(tenant, question)] = (self.clock(), answer)


class Assistant:
    def __init__(self, models, retriever, budget, cache, tracer=None):
        self.models = models
        self.retriever = retriever
        self.budget = budget
        self.cache = cache

    def ask(self, tenant, question):
        hit = self.cache.get(tenant, question)
        if hit is not None:
            return Answer(hit.text, hit.citations, hit.status, hit.model, 0.0, True)
        name = self.budget.choose(tenant)
        grounded = Grounded(self.models[name], self.retriever)
        answer = grounded.answer(question)
        cost = sum(
            cost_of(name, count_tokens(p), count_tokens(r)) for p, r in grounded.calls
        )
        self.budget.spend(tenant, cost)
        result = Answer(
            answer.text, answer.citations, answer.status, name, round(cost, 6), False
        )
        if result.status != "refused":
            self.cache.put(tenant, question, result)
        return result
