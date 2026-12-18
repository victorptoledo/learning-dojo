"""Moving an AI feature to a new model, safely: data, shadow, experiment, configuration, drift. See README.md."""

import hashlib
import math
import re
from dataclasses import dataclass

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


def wilson_lower(successes, trials, z=1.96):
    """Lower bound of the Wilson score interval: a win rate you can trust with few samples."""
    if trials == 0:
        return 0.0
    p = successes / trials
    centre = p + z * z / (2 * trials)
    spread = z * math.sqrt(p * (1 - p) / trials + z * z / (4 * trials * trials))
    return round((centre - spread) / (1 + z * z / trials), 4)


@dataclass
class ShadowReport:
    requests: int
    wins: int
    losses: int
    ties: int
    candidate_errors: int
    win_rate: float
    win_rate_lower: float


class ShadowRunner:
    """Users always get the primary's reply; the candidate answers the same request on the side."""

    def __init__(self, primary, candidate, grader):
        self.primary = primary
        self.candidate = candidate
        self.grader = grader
        self.counts = {"win": 0, "loss": 0, "tie": 0}
        self.requests = 0
        self.candidate_errors = 0

    def handle(self, request):
        reply = self.primary(request)
        self.requests += 1
        try:
            shadow = self.candidate(request)
        except Exception:
            self.candidate_errors += 1
            return reply
        verdict = self.grader(request, reply, shadow)
        if verdict not in self.counts:
            raise ValueError(f"grader said {verdict!r}")
        self.counts[verdict] += 1
        return reply

    def report(self):
        wins, losses = self.counts["win"], self.counts["loss"]
        decided = wins + losses
        return ShadowReport(
            self.requests,
            wins,
            losses,
            self.counts["tie"],
            self.candidate_errors,
            round(wins / decided, 4) if decided else 0.0,
            wilson_lower(wins, decided),
        )


Z_ALPHA = 1.959964  # two-sided 5%
Z_POWER = 0.841621  # 80% power


def sample_size(p_base, mde):
    """Users per arm to detect an absolute lift of mde over p_base, at 5% significance and 80% power."""
    if not 0 < p_base < 1 or mde <= 0 or p_base + mde >= 1:
        raise ValueError("need 0 < p_base < p_base + mde < 1")
    p1, p2 = p_base, p_base + mde
    pbar = (p1 + p2) / 2
    n = (Z_ALPHA * math.sqrt(2 * pbar * (1 - pbar)) + Z_POWER * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / mde**2
    return math.ceil(n)


def srm_p_value(n_a, n_b, share_a=0.5):
    """Chi-square test (1 degree of freedom) that the split matches the planned share."""
    total = n_a + n_b
    expected_a, expected_b = total * share_a, total * (1 - share_a)
    chi2 = (n_a - expected_a) ** 2 / expected_a + (n_b - expected_b) ** 2 / expected_b
    return round(math.erfc(math.sqrt(chi2 / 2)), 6)


@dataclass(frozen=True)
class Comparison:
    diff: float
    p_value: float
    low: float
    high: float


def compare_rates(successes_a, n_a, successes_b, n_b):
    """B minus A: the difference, a two-sided p-value (pooled z test) and a 95% interval."""
    pa, pb = successes_a / n_a, successes_b / n_b
    pooled = (successes_a + successes_b) / (n_a + n_b)
    se_pooled = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    z = (pb - pa) / se_pooled if se_pooled else 0.0
    se = math.sqrt(pa * (1 - pa) / n_a + pb * (1 - pb) / n_b)
    diff = pb - pa
    return Comparison(round(diff, 4), round(math.erfc(abs(z) / math.sqrt(2)), 4),
                      round(diff - Z_ALPHA * se, 4), round(diff + Z_ALPHA * se, 4))


def decide(experiment, planned_per_arm):
    """experiment: {"primary": (sa, na, sb, nb), "guardrails": {name: (sa, na, sb, nb)}}; bad outcomes are counted in guardrails."""
    sa, na, sb, nb = experiment["primary"]
    if srm_p_value(na, nb) < 0.001:
        return "invalid: sample ratio mismatch"
    if min(na, nb) < planned_per_arm:
        return "keep running"
    for name in sorted(experiment.get("guardrails", {})):
        ga, gna, gb, gnb = experiment["guardrails"][name]
        result = compare_rates(ga, gna, gb, gnb)
        if result.diff > 0 and result.p_value < 0.05:
            return f"stop: {name} got worse"
    result = compare_rates(sa, na, sb, nb)
    if result.p_value < 0.05:
        return "ship" if result.diff > 0 else "stop: primary got worse"
    return "no difference"
