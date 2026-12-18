"""A tiny Spark: lazy datasets in partitions, shuffles, joins and sessions. See README.md."""

import zlib


class Context:
    """Creates datasets and counts the work actions do."""

    def __init__(self):
        self.jobs = 0
        self.tasks = 0
        self.shuffle_records = 0
        self.last_join = None

    def parallelize(self, rows, partitions=2):
        if partitions < 1:
            raise ValueError("a dataset needs at least one partition")
        rows = list(rows)
        n = len(rows)
        parts = [
            rows[i * n // partitions : (i + 1) * n // partitions]
            for i in range(partitions)
        ]
        return Dataset(
            self, lambda i: list(parts[i]), partitions, [f"parallelize({partitions})"]
        )


def partition_for(key, partitions):
    return zlib.crc32(repr(key).encode()) % partitions


class Dataset:
    """Partitions computed only when an action asks for them."""

    def __init__(self, ctx, compute, num_partitions, plan):
        self.ctx = ctx
        self._compute = compute
        self.num_partitions = num_partitions
        self.plan = plan
        self._cache = None

    def _partition(self, i):
        if self._cache is None:
            return self._compute(i)
        if i not in self._cache:
            self._cache[i] = self._compute(i)
        return self._cache[i]

    def _narrow(self, label, fn):
        parent = self
        return Dataset(
            self.ctx,
            lambda i: fn(parent._partition(i)),
            self.num_partitions,
            [*self.plan, label],
        )

    def map(self, f):
        return self._narrow("map", lambda rows: [f(r) for r in rows])

    def filter(self, f):
        return self._narrow("filter", lambda rows: [r for r in rows if f(r)])

    def flat_map(self, f):
        return self._narrow("flat_map", lambda rows: [x for r in rows for x in f(r)])

    def cache(self):
        if self._cache is None:
            self._cache = {}
        return self

    def explain(self):
        return list(self.plan)

    def _run(self, indices):
        self.ctx.jobs += 1
        parts = []
        for i in indices:
            self.ctx.tasks += 1
            parts.append(self._partition(i))
        return parts

    def glom(self):
        return self._run(range(self.num_partitions))

    def collect(self):
        return [row for part in self.glom() for row in part]

    def count(self):
        return sum(len(part) for part in self.glom())

    def take(self, n):
        self.ctx.jobs += 1
        out = []
        for i in range(self.num_partitions):
            if len(out) >= n:
                break
            self.ctx.tasks += 1
            out.extend(self._partition(i))
        return out[:n]

    def _exchange(self, label, partitions, combine=None, finish=None):
        """A shuffle: every parent partition is split by key into `partitions` buckets, once."""
        parent = self
        n = partitions or self.num_partitions
        if n < 1:
            raise ValueError("a dataset needs at least one partition")
        buckets = []

        def compute(i):
            if not buckets:
                buckets.extend([] for _ in range(n))
                for p in range(parent.num_partitions):
                    parent.ctx.tasks += 1
                    rows = parent._partition(p)
                    if combine is not None:
                        rows = combine(rows)
                    for key, value in rows:
                        buckets[partition_for(key, n)].append((key, value))
                        parent.ctx.shuffle_records += 1
            rows = list(buckets[i])
            return finish(rows) if finish is not None else rows

        return Dataset(self.ctx, compute, n, [*self.plan, f"{label}({n})"])

    def partition_by(self, partitions=None):
        return self._exchange("partition_by", partitions)

    def reduce_by_key(self, f, partitions=None):
        def combine(rows):
            acc = {}
            for key, value in rows:
                acc[key] = f(acc[key], value) if key in acc else value
            return list(acc.items())

        return self._exchange("reduce_by_key", partitions, combine, combine)

    def group_by_key(self, partitions=None):
        def group(rows):
            acc = {}
            for key, value in rows:
                acc.setdefault(key, []).append(value)
            return list(acc.items())

        return self._exchange("group_by_key", partitions, None, group)

    def partition_sizes(self):
        return [len(part) for part in self.glom()]

    def join(self, other, how="inner", broadcast_threshold=10):
        if how not in ("inner", "left"):
            raise ValueError(f"unknown join {how!r}")

        def probe(rows, table):
            out = []
            for key, value in rows:
                matches = table.get(key)
                if matches:
                    out.extend((key, (value, match)) for match in matches)
                elif how == "left":
                    out.append((key, (value, None)))
            return out

        def build(rows):
            table = {}
            for key, value in rows:
                table.setdefault(key, []).append(value)
            return table

        if other.count() <= broadcast_threshold:
            self.ctx.last_join = "broadcast"
            table = build(other.collect())
            return self._narrow(
                f"broadcast_join({how})", lambda rows: probe(rows, table)
            )
        self.ctx.last_join = "shuffle"
        n = max(self.num_partitions, other.num_partitions)
        left, right = self.partition_by(n), other.partition_by(n)

        def compute(i):
            return probe(left._partition(i), build(right._partition(i)))

        return Dataset(self.ctx, compute, n, [*left.plan, f"shuffle_join({how})"])

    def salted_join(self, other, salts):
        """A shuffle join where every key is spread over `salts` partitions."""
        if salts < 1:
            raise ValueError("at least one salt")

        def salt_left(rows):
            return [((key, i % salts), value) for i, (key, value) in enumerate(rows)]

        def salt_right(rows):
            return [((key, s), value) for key, value in rows for s in range(salts)]

        left = self._narrow("salt", salt_left)
        right = other._narrow("explode_salts", salt_right)
        joined = left.join(right, broadcast_threshold=-1)
        return joined.map(lambda kv: (kv[0][0], kv[1]))
