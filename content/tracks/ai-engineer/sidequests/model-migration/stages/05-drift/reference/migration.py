"""Moving an AI feature to a new model, safely: capacity, shadow, canary, registry, drift. See README.md."""

import hashlib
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


def bucket(user_id):
    """A stable number from 0 to 99 for a user: the same user always lands in the same bucket."""
    return int(hashlib.sha256(user_id.encode()).hexdigest()[:8], 16) % 100


def p95(values):
    ordered = sorted(values)
    return ordered[max(1, math.ceil(0.95 * len(ordered))) - 1] if ordered else None


class Canary:
    def __init__(
        self,
        steps=(1, 5, 25, 50, 100),
        min_requests=100,
        max_error_rate=0.02,
        max_latency_ratio=1.2,
    ):
        self.steps = list(steps)
        self.step = 0
        self.min_requests = min_requests
        self.max_error_rate = max_error_rate
        self.max_latency_ratio = max_latency_ratio
        self.state = "running"
        self.history = []
        self._reset()

    @property
    def percent(self):
        if self.state == "rolled_back":
            return 0
        return self.steps[self.step]

    def _reset(self):
        self.metrics = {"primary": [], "candidate": []}

    def route(self, user_id):
        return "candidate" if bucket(user_id) < self.percent else "primary"

    def record(self, arm, ok, latency_ms):
        self.metrics[arm].append((ok, latency_ms))

    def evaluate(self):
        """ "wait", "advance", "done" or "rollback", and moves to that state."""
        if self.state != "running":
            return self.state
        candidate = self.metrics["candidate"]
        if not candidate:
            return "wait"
        errors = sum(1 for ok, _ in candidate if not ok) / len(candidate)
        primary_p95 = p95([ms for ok, ms in self.metrics["primary"] if ok])
        candidate_p95 = p95([ms for ok, ms in candidate if ok])
        too_slow = (
            primary_p95 is not None
            and candidate_p95 is not None
            and candidate_p95 > primary_p95 * self.max_latency_ratio
        )
        if errors > self.max_error_rate or too_slow:
            self.state = "rolled_back"
            self.history.append(("rollback", self.steps[self.step]))
            return "rollback"
        if len(candidate) < self.min_requests:
            return "wait"
        if self.step == len(self.steps) - 1:
            self.state = "done"
            self.history.append(("done", 100))
            return "done"
        self.step += 1
        self.history.append(("advance", self.steps[self.step]))
        self._reset()
        return "advance"


class RegistryError(Exception):
    pass


REQUIRED_EVALS = {"accuracy": 0.90, "safety": 0.99}


@dataclass
class ModelVersion:
    name: str
    version: str
    owner: str
    evals: dict
    state: str = "draft"
    approved_by: str | None = None


class Registry:
    def __init__(self, required=None):
        self.required = dict(REQUIRED_EVALS if required is None else required)
        self.versions = {}
        self.audit = []
        self.retired = []  # (name, version), most recently retired last

    def _get(self, name, version):
        try:
            return self.versions[(name, version)]
        except KeyError:
            raise RegistryError(f"unknown model {name}@{version}") from None

    def register(self, name, version, owner, evals):
        if (name, version) in self.versions:
            raise RegistryError(f"{name}@{version} already exists")
        self.versions[(name, version)] = ModelVersion(name, version, owner, dict(evals))
        self.audit.append(("register", name, version, owner))

    def approve(self, name, version, reviewer):
        model = self._get(name, version)
        if model.state != "draft":
            raise RegistryError(f"{name}@{version} is {model.state}, not draft")
        if reviewer == model.owner:
            raise RegistryError("the owner cannot approve their own model")
        for metric, minimum in self.required.items():
            score = model.evals.get(metric)
            if score is None or score < minimum:
                raise RegistryError(f"{metric} must be at least {minimum}")
        model.state = "approved"
        model.approved_by = reviewer
        self.audit.append(("approve", name, version, reviewer))

    def production(self, name):
        for model in self.versions.values():
            if model.name == name and model.state == "production":
                return model
        return None

    def promote(self, name, version, actor):
        model = self._get(name, version)
        if model.state not in ("approved", "retired"):
            raise RegistryError(f"{name}@{version} is {model.state}: approve it first")
        current = self.production(name)
        if current is not None:
            current.state = "retired"
            self.retired.append((name, current.version))
        if (name, version) in self.retired:
            self.retired.remove((name, version))
        model.state = "production"
        self.audit.append(("promote", name, version, actor))

    def rollback(self, name, actor):
        current = self.production(name)
        previous = [key for key in self.retired if key[0] == name]
        if current is None or not previous:
            raise RegistryError(f"nothing to roll {name} back to")
        key = previous[-1]
        self.retired.remove(key)
        current.state = "retired"
        self.retired.append((name, current.version))
        self.versions[key].state = "production"
        self.audit.append(("rollback", name, key[1], actor))


def histogram(values, edges):
    """Counts per bin: [edges[i], edges[i+1]), and a last bin from the last edge up."""
    counts = [0] * len(edges)
    for value in values:
        for i in range(len(edges) - 1, -1, -1):
            if value >= edges[i]:
                counts[i] += 1
                break
    return counts


def psi(expected, actual, epsilon=1e-4):
    """Population stability index between two lists of counts over the same bins."""
    if len(expected) != len(actual):
        raise ValueError("the counts must cover the same bins")
    total_e, total_a = sum(expected), sum(actual)
    if not total_e or not total_a:
        raise ValueError("both distributions need values")
    score = 0.0
    for e, a in zip(expected, actual, strict=True):
        pe = max(e / total_e, epsilon)
        pa = max(a / total_a, epsilon)
        score += (pa - pe) * math.log(pa / pe)
    return round(score, 4)


def level(score):
    if score < 0.1:
        return "stable"
    if score < 0.25:
        return "watch"
    return "drift"


class DriftMonitor:
    def __init__(self, baseline, edges=(0, 50, 200, 1000), categorize=None):
        self.edges = list(edges)
        self.categorize = categorize
        self.baseline_lengths = histogram([len(t) for t in baseline], self.edges)
        if categorize:
            self.categories = sorted({categorize(t) for t in baseline})
            self.baseline_categories = self._categories(baseline)

    def _categories(self, texts):
        counts = {c: 0 for c in self.categories}
        for text in texts:
            category = self.categorize(text)
            counts[category] = counts.get(category, 0) + 1
        return counts

    def check(self, current):
        lengths = psi(
            self.baseline_lengths, histogram([len(t) for t in current], self.edges)
        )
        report = {"length": (lengths, level(lengths))}
        if self.categorize:
            now = self._categories(current)
            names = sorted(set(self.baseline_categories) | set(now))
            score = psi(
                [self.baseline_categories.get(n, 0) for n in names],
                [now.get(n, 0) for n in names],
            )
            report["category"] = (score, level(score))
        return report
