"""A small Prometheus client library. See README.md."""

import re

METRIC_NAME = re.compile(r"[a-zA-Z_:][a-zA-Z0-9_:]*")
LABEL_NAME = re.compile(r"[a-zA-Z_][a-zA-Z0-9_]*")
OVERFLOW = "__overflow__"


class Registry:
    def counter(self, name, help, label_names=(), max_series=1000):
        raise NotImplementedError("todo: write counter")

    def gauge(self, name, help, label_names=(), max_series=1000):
        raise NotImplementedError("todo: write gauge")

    def histogram(self, name, help, buckets, label_names=(), max_series=1000):
        raise NotImplementedError("todo: write histogram")

    def render(self):
        raise NotImplementedError("todo: write render")
