"""A small Prometheus client library. See README.md."""

import re
from bisect import bisect_left
from itertools import accumulate

METRIC_NAME = re.compile(r"[a-zA-Z_:][a-zA-Z0-9_:]*")
LABEL_NAME = re.compile(r"[a-zA-Z_][a-zA-Z0-9_]*")
OVERFLOW = "__overflow__"


def number(value):
    value = float(value)
    return str(int(value)) if value.is_integer() else repr(value)


def escape(text):
    return text.replace("\\", "\\\\").replace("\n", "\\n")


def line(name, labels, value):
    inside = ",".join(f'{key}="{escape(text).replace(chr(34), chr(92) + chr(34))}"' for key, text in labels)
    return f"{name}{{{inside}}} {number(value)}" if inside else f"{name} {number(value)}"


class CounterSeries:
    def __init__(self):
        self.value = 0

    def inc(self, amount=1):
        if amount < 0:
            raise ValueError("a counter only goes up")
        self.value += amount


class GaugeSeries:
    def __init__(self):
        self.value = 0

    def set(self, value):
        self.value = value

    def inc(self, amount=1):
        self.value += amount

    def dec(self, amount=1):
        self.value -= amount


class HistogramSeries:
    def __init__(self, bounds):
        self.bounds = bounds
        self.counts = [0] * (len(bounds) + 1)
        self.sum = 0

    def observe(self, value):
        self.counts[bisect_left(self.bounds, value)] += 1
        self.sum += value


class Metric:
    def __init__(self, name, help, kind, label_names, max_series, new_series):
        self.name, self.help, self.kind = name, help, kind
        self.label_names = tuple(label_names)
        self.max_series = max_series
        self.new_series = new_series
        self.series = {}
        if not self.label_names:
            self.series[()] = new_series()

    def labels(self, **values):
        if set(values) != set(self.label_names):
            raise ValueError(f"{self.name} needs the labels {self.label_names}")
        key = tuple(str(values[name]) for name in self.label_names)
        if key not in self.series and len(self.series) >= self.max_series:
            key = (OVERFLOW,) * len(self.label_names)
        if key not in self.series:
            self.series[key] = self.new_series()
        return self.series[key]

    def __getattr__(self, method):
        # A metric without labels acts as its only series.
        series = self.__dict__.get("series", {})
        if () in series and not method.startswith("_"):
            return getattr(series[()], method)
        raise AttributeError(method)

    def lines(self):
        yield f"# HELP {self.name} {escape(self.help)}"
        yield f"# TYPE {self.name} {self.kind}"
        for key, series in sorted(self.series.items()):
            labels = list(zip(self.label_names, key))
            if self.kind != "histogram":
                yield line(self.name, labels, series.value)
                continue
            bounds = [number(bound) for bound in series.bounds] + ["+Inf"]
            for bound, count in zip(bounds, accumulate(series.counts)):
                yield line(f"{self.name}_bucket", [*labels, ("le", bound)], count)
            yield line(f"{self.name}_sum", labels, series.sum)
            yield line(f"{self.name}_count", labels, sum(series.counts))


class Registry:
    def __init__(self):
        self.metrics = {}

    def _add(self, name, help, kind, label_names, max_series, new_series):
        if not METRIC_NAME.fullmatch(name):
            raise ValueError(f"bad metric name {name!r}")
        if name in self.metrics:
            raise ValueError(f"{name} is already registered")
        for label in label_names:
            reserved = label.startswith("__") or (kind == "histogram" and label == "le")
            if reserved or not LABEL_NAME.fullmatch(label):
                raise ValueError(f"bad label name {label!r}")
        self.metrics[name] = Metric(name, help, kind, label_names, max_series, new_series)
        return self.metrics[name]

    def counter(self, name, help, label_names=(), max_series=1000):
        if not name.endswith("_total"):
            raise ValueError("a counter's name ends in _total")
        return self._add(name, help, "counter", label_names, max_series, CounterSeries)

    def gauge(self, name, help, label_names=(), max_series=1000):
        return self._add(name, help, "gauge", label_names, max_series, GaugeSeries)

    def histogram(self, name, help, buckets, label_names=(), max_series=1000):
        bounds = tuple(buckets)
        if not bounds or any(a >= b for a, b in zip(bounds, bounds[1:])):
            raise ValueError("buckets must be strictly increasing")
        return self._add(
            name, help, "histogram", label_names, max_series, lambda: HistogramSeries(bounds)
        )

    def render(self):
        rows = [row for _, metric in sorted(self.metrics.items()) for row in metric.lines()]
        return "".join(row + "\n" for row in rows)
