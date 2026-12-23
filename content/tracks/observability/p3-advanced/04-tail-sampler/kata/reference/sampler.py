"""A tail sampler for traces. See README.md."""

from collections import OrderedDict

DIGITS = 13


def fraction(trace_id):
    """A number from 0 up to 1, always the same for a trace ID."""
    return int(trace_id[-DIGITS:], 16) / 16**DIGITS


def failed(spans):
    return any(span["status"] == "ERROR" for span in spans)


def errors():
    return lambda spans: 1 if failed(spans) else 0


def slower_than(seconds):
    def policy(spans):
        took = max(span["end"] for span in spans) - min(span["start"] for span in spans)
        return 1 if took >= seconds else 0

    return policy


def having(key, value, probability=1):
    return lambda spans: (
        probability if any(key in span and span[key] == value for span in spans) else 0
    )


def baseline(probability):
    return lambda spans: probability


class TailSampler:
    def __init__(self, policies, wait, export, max_traces=1000, max_decisions=10000):
        self.policies = policies
        self.wait = wait
        self.export = export
        self.max_traces = max_traces
        self.max_decisions = max_decisions
        self.waiting = OrderedDict()  # trace ID -> (arrival of the first span, spans)
        self.decisions = OrderedDict()  # trace ID -> weight, or None when dropped
        self.stats = {"kept": 0, "dropped": 0, "early": 0}

    def add(self, span, now):
        self.tick(now)
        trace_id = span["trace_id"]
        if trace_id in self.decisions:
            weight = self.decisions[trace_id]
            if weight is not None:
                self.export([span], weight)
            return
        if trace_id not in self.waiting:
            if len(self.waiting) >= self.max_traces:
                self.stats["early"] += 1
                self._decide(next(iter(self.waiting)))
            self.waiting[trace_id] = (now, [])
        self.waiting[trace_id][1].append(span)

    def tick(self, now):
        while self.waiting:
            trace_id, (arrived, _) = next(iter(self.waiting.items()))
            if now - arrived < self.wait:
                break
            self._decide(trace_id)

    def flush(self):
        while self.waiting:
            self._decide(next(iter(self.waiting)))

    def _decide(self, trace_id):
        _, spans = self.waiting.pop(trace_id)
        probability = max((policy(spans) for policy in self.policies), default=0)
        weight = 1 / probability if fraction(trace_id) < probability else None
        self.decisions[trace_id] = weight
        if len(self.decisions) > self.max_decisions:
            self.decisions.popitem(last=False)
        if weight is None:
            self.stats["dropped"] += 1
        else:
            self.stats["kept"] += 1
            self.export(spans, weight)


def estimate(exported):
    """The number of traces before sampling, and their error ratio."""
    traces = sum(weight for _, weight in exported)
    bad = sum(weight for spans, weight in exported if failed(spans))
    return {"traces": traces, "error_ratio": bad / traces if traces else 0}
