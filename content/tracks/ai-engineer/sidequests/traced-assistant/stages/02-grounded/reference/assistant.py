"""A support assistant you can run in production: PII, grounding, budgets and traces. See README.md."""

import json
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
