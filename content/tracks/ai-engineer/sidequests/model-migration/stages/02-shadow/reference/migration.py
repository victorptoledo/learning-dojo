"""Moving an AI feature to a new model, safely: capacity, shadow, canary, registry, drift. See README.md."""

import math
from dataclasses import dataclass

BYTES_PER_GB = 1_000_000_000


def weights_gb(params_billion, bits):
    """Memory for the weights alone: parameters × bits / 8, in GB (10^9 bytes), 2 decimals."""
    return round(params_billion * 1e9 * bits / 8 / BYTES_PER_GB, 2)


def kv_cache_gb(layers, kv_heads, head_dim, tokens, batch, bytes_per_value=2):
    """Keys and values for every layer, head and token of every sequence in the batch."""
    return round(
        2
        * layers
        * kv_heads
        * head_dim
        * tokens
        * batch
        * bytes_per_value
        / BYTES_PER_GB,
        2,
    )


def gpus_needed(model, gpu_gb, tokens, batch, bits=16, headroom=0.9):
    """GPUs to hold the weights and the KV cache, using `headroom` of each GPU's memory."""
    total = weights_gb(model["params_billion"], bits) + kv_cache_gb(
        model["layers"], model["kv_heads"], model["head_dim"], tokens, batch
    )
    return math.ceil(round(total / (gpu_gb * headroom), 6))


def max_batch(model, gpus, gpu_gb, tokens, bits=16, headroom=0.9):
    """The largest batch of `tokens`-long sequences that fits; 0 when the weights alone do not fit."""
    free = gpus * gpu_gb * headroom - weights_gb(model["params_billion"], bits)
    per_sequence = (
        2
        * model["layers"]
        * model["kv_heads"]
        * model["head_dim"]
        * tokens
        * 2
        / BYTES_PER_GB
    )
    return max(0, math.floor(round(free / per_sequence, 6)))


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
