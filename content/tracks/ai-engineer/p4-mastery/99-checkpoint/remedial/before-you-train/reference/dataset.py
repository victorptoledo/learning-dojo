import json
import random
import re
from collections import defaultdict
from dataclasses import dataclass
from typing import Any

ROLES = {"system", "user", "assistant"}


@dataclass(frozen=True)
class Example:
    line: int
    messages: list[dict[str, str]]


def _is_message(message: Any) -> bool:
    return isinstance(message, dict) and isinstance(message.get("role"), str) and isinstance(message.get("content"), str)


def _problem(messages: Any) -> str | None:
    if not isinstance(messages, list) or not messages or not all(map(_is_message, messages)):
        return "no messages"
    roles = [message["role"] for message in messages]
    for role in roles:
        if role not in ROLES:
            return f"unknown role: {role}"
    turns = roles[1:] if roles[0] == "system" else roles
    if any(role != ("user", "assistant")[i % 2] for i, role in enumerate(turns)):
        return "roles out of order"
    if roles[-1] != "assistant":
        return "must end with assistant"
    if any(message["role"] == "assistant" and not message["content"].strip() for message in messages):
        return "empty answer"
    return None


def read(text: str) -> tuple[list[Example], list[str]]:
    examples, problems = [], []
    # Only \n ends a line: splitlines() would also cut at characters inside of a text.
    for number, line in enumerate(text.split("\n"), start=1):
        if not line.strip():
            continue
        try:
            data = json.loads(line)
        except ValueError:
            problems.append(f"line {number}: no JSON")
            continue
        messages = data.get("messages") if isinstance(data, dict) else None
        if problem := _problem(messages):
            problems.append(f"line {number}: {problem}")
        else:
            examples.append(Example(number, messages))
    return examples, problems


def _simple(text: str) -> str:
    return " ".join(text.casefold().split())


def _words(text: str) -> str:
    return re.sub(r"[\W_]+", "", text.casefold())


def _questions(example: Example) -> list[str]:
    return [_words(message["content"]) for message in example.messages if message["role"] == "user"]


def duplicates(examples: list[Example]) -> list[tuple[int, int]]:
    first: dict[tuple[tuple[str, str], ...], int] = {}
    pairs = []
    for example in examples:
        key = tuple((message["role"], _simple(message["content"])) for message in example.messages)
        if key in first:
            pairs.append((first[key], example.line))
        else:
            first[key] = example.line
    return pairs


def leaks(train: list[Example], test: list[Example]) -> list[int]:
    known = {question for example in train for question in _questions(example)}
    return [example.line for example in test if _questions(example)[-1] in known]


def split(examples: list[Example], part: float, seed: int) -> tuple[list[Example], list[Example]]:
    size = round(len(examples) * part)
    groups: defaultdict[str, list[Example]] = defaultdict(list)
    for example in examples:
        groups[_questions(example)[0]].append(example)
    shuffled = list(groups.values())
    random.Random(seed).shuffle(shuffled)
    chosen: set[int] = set()
    for group in shuffled:
        if len(chosen) + len(group) <= size:
            chosen |= {example.line for example in group}
    train = [example for example in examples if example.line not in chosen]
    return train, [example for example in examples if example.line in chosen]
