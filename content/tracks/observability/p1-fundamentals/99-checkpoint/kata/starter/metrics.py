"""Given: a minimal metrics recorder. Do not edit; it is what your telemetry writes to."""

BUCKETS = (0.05, 0.1, 0.25, 0.5, 1, 2.5)


class Metrics:
    def __init__(self):
        self.values = {}

    def add(self, name, amount=1, **labels):
        """Adds to a counter or a gauge."""
        key = (name, tuple(sorted(labels.items())))
        self.values[key] = self.values.get(key, 0) + amount

    def observe(self, name, seconds, **labels):
        """Records a duration in a cumulative histogram."""
        self.add(f"{name}_count", 1, **labels)
        self.add(f"{name}_sum", seconds, **labels)
        for bound in BUCKETS:
            self.add(f"{name}_bucket", int(seconds <= bound), le=str(bound), **labels)

    def get(self, name, **labels):
        """The value of a series, or None when it does not exist."""
        return self.values.get((name, tuple(sorted(labels.items()))))

    def series(self, name):
        """The label sets that exist for a metric."""
        return [dict(labels) for metric, labels in self.values if metric == name]
