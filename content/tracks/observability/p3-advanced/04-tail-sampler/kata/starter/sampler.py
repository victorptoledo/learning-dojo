"""A tail sampler for traces. See README.md."""


def fraction(trace_id):
    """A number from 0 up to 1, always the same for a trace ID."""
    raise NotImplementedError("todo: write fraction")


def errors():
    raise NotImplementedError("todo: write errors")


def slower_than(seconds):
    raise NotImplementedError("todo: write slower_than")


def having(key, value, probability=1):
    raise NotImplementedError("todo: write having")


def baseline(probability):
    raise NotImplementedError("todo: write baseline")


class TailSampler:
    def __init__(self, policies, wait, export, max_traces=1000, max_decisions=10000):
        self.stats = {"kept": 0, "dropped": 0, "early": 0}

    def add(self, span, now):
        raise NotImplementedError("todo: write add")

    def tick(self, now):
        raise NotImplementedError("todo: write tick")

    def flush(self):
        raise NotImplementedError("todo: write flush")


def estimate(exported):
    """The number of traces before sampling, and their error ratio."""
    raise NotImplementedError("todo: write estimate")
