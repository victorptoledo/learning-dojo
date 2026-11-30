"""Routing, parallel sections, votes and escalation over models passed in. See README.md.

A model is a function `model(system: str, user: str) -> str`.
"""

import html
import math
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

ROUTER_SYSTEM = (
    "You route customer requests. Answer with exactly one <route>NAME</route> tag "
    "naming one of these routes:"
)
RETRY_NOTE = "Your last answer had no valid <route> tag. Answer with exactly one <route>NAME</route> tag."
SECTION_SYSTEM = (
    "Take notes from one section of a document that help answer the question. "
    "If the section has nothing relevant, answer NONE."
)
COMBINE_SYSTEM = "Answer the question using only the notes, which are in document order."
NOT_FOUND = "not found"
SMALL_COST = 1
LARGE_COST = 10

ROUTE_TAG = re.compile(r"<route>\s*([a-z0-9_-]+)\s*</route>")
ANSWER_TAG = re.compile(r"<answer>(.*?)</answer>", re.DOTALL)


def escape(text):
    return html.escape(text, quote=False)


def tokens(text):
    return math.ceil(len(text) / 4)


@dataclass(frozen=True)
class Routed:
    route: str
    attempts: int
    fallback: bool


@dataclass(frozen=True)
class Vote:
    answer: str | None
    votes: int
    samples: int


@dataclass(frozen=True)
class Answer:
    text: str | None
    model: str
    cost: int


def router_prompt(request, routes):
    lines = [f'<route name="{name}">{escape(description)}</route>' for name, description in routes.items()]
    return ROUTER_SYSTEM + "\n" + "\n".join(lines), f"<request>{escape(request)}</request>"


def route(model, request, routes, fallback="general"):
    if fallback not in routes:
        raise ValueError(f"fallback route {fallback!r} is not a route")
    system, user = router_prompt(request, routes)
    for attempt in (1, 2):
        match = ROUTE_TAG.search(model(system, user))
        if match and match.group(1) in routes:
            return Routed(match.group(1), attempt, False)
        user = user + "\n" + RETRY_NOTE
    return Routed(fallback, 2, True)


def sections(document, budget):
    if budget < 1:
        raise ValueError("budget must be at least 1 token")
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", document) if part.strip()]
    result = []
    for paragraph in paragraphs:
        if result and tokens(result[-1] + "\n\n" + paragraph) <= budget:
            result[-1] = result[-1] + "\n\n" + paragraph
        else:
            result.append(paragraph)
    return result


def map_reduce(model, document, question, budget, workers=4):
    parts = sections(document, budget)
    asked = f"<question>{escape(question)}</question>"

    def note(index, part):
        return model(SECTION_SYSTEM, f'<section index="{index}">{escape(part)}</section>\n{asked}')

    with ThreadPoolExecutor(max_workers=workers) as pool:
        notes = list(pool.map(note, range(1, len(parts) + 1), parts))
    kept = [(i, n.strip()) for i, n in enumerate(notes, 1) if n.strip() and n.strip().upper() != "NONE"]
    if not kept:
        return NOT_FOUND
    joined = "\n".join(f'<note section="{i}">{escape(n)}</note>' for i, n in kept)
    return model(COMBINE_SYSTEM, f"{joined}\n{asked}")


def normalize(text):
    return " ".join(text.split()).casefold()


def extract_answer(reply):
    match = ANSWER_TAG.search(reply)
    if not match:
        return None
    return normalize(match.group(1)) or None


def vote(model, system, user, samples=5, needed=3):
    if not 1 <= needed <= samples:
        raise ValueError("needed must be between 1 and samples")
    counts = Counter()
    for taken in range(1, samples + 1):
        answer = extract_answer(model(system, user))
        if answer is not None:
            counts[answer] += 1
            if counts[answer] >= needed:
                return Vote(answer, counts[answer], taken)
        best = max(counts.values(), default=0)
        if best + (samples - taken) < needed:
            return Vote(None, best, taken)
    return Vote(None, max(counts.values(), default=0), samples)


def answer(small, large, system, user, samples=5, needed=3, max_cost=None):
    result = vote(small, system, user, samples, needed)
    cost = result.samples * SMALL_COST
    if result.answer is not None:
        return Answer(result.answer, "small", cost)
    if max_cost is not None and cost + LARGE_COST > max_cost:
        return Answer(None, "small", cost)
    return Answer(extract_answer(large(system, user)), "large", cost + LARGE_COST)
