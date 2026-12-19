"""Moving an AI feature to a new model, safely: data, shadow, experiment, configuration, drift. See README.md."""

import hashlib
import math
import re

ROLES = ("system", "user", "assistant")
MAX_TOKENS = 4096


def count_tokens(text):
    """A rough count, about four characters a token, as most tokenizers give for English."""
    return math.ceil(len(text) / 4)


def check_example(example):
    messages = example.get("messages") if isinstance(example, dict) else None
    if not isinstance(messages, list) or not messages:
        return ["no messages"]
    problems = []
    expected = "user"
    for i, message in enumerate(messages, start=1):
        role = message.get("role") if isinstance(message, dict) else None
        content = message.get("content") if isinstance(message, dict) else None
        if role not in ROLES:
            problems.append(f"message {i}: unknown role {role!r}")
            continue
        if not isinstance(content, str) or not content.strip():
            problems.append(f"message {i}: empty content")
        if role == "system":
            if i != 1:
                problems.append(f"message {i}: system must come first")
            continue
        if role != expected:
            problems.append(f"message {i}: expected {expected}, got {role}")
        expected = "assistant" if role == "user" else "user"
    if not problems and messages[-1].get("role") != "assistant":
        problems.append("the last message must be the assistant's")
    if not problems:
        tokens = sum(count_tokens(m["content"]) for m in messages)
        if tokens > MAX_TOKENS:
            problems.append(f"too long: {tokens} tokens > {MAX_TOKENS}")
    return problems


def normalize(text):
    return " ".join(re.findall(r"\w+", text.lower()))


def dedupe(examples):
    seen, kept = set(), []
    for example in examples:
        key = tuple(normalize(m["content"]) for m in example["messages"] if m["role"] != "system")
        if key in seen:
            continue
        seen.add(key)
        kept.append(example)
    return kept, len(examples) - len(kept)


def split(examples, group_key, eval_share=0.1):
    """Whole groups go to one side, chosen by a stable hash, so no conversation leaks into eval."""
    if not 0 <= eval_share < 1:
        raise ValueError("eval_share must be in [0, 1)")
    train, evaluation = [], []
    for example in examples:
        digest = hashlib.sha256(str(group_key(example)).encode()).hexdigest()
        (evaluation if int(digest[:8], 16) % 1000 < eval_share * 1000 else train).append(example)
    return train, evaluation


def prepare(examples, group_key, eval_share=0.1):
    invalid, valid = {}, []
    for index, example in enumerate(examples):
        problems = check_example(example)
        if problems:
            invalid[index] = problems
        else:
            valid.append(example)
    unique, duplicates = dedupe(valid)
    train, evaluation = split(unique, group_key, eval_share)
    return {
        "received": len(examples),
        "invalid": invalid,
        "duplicates": duplicates,
        "train": len(train),
        "eval": len(evaluation),
        "train_tokens": sum(count_tokens(m["content"]) for e in train for m in e["messages"]),
    }
