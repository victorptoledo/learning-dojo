"""A tiny Spark: lazy datasets in partitions, shuffles, joins and sessions. See README.md."""


class Context:
    """Creates datasets and counts the work actions do."""

    def __init__(self):
        self.jobs = 0
        self.tasks = 0

    def parallelize(self, rows, partitions=2):
        raise NotImplementedError("todo: split the rows into partitions")


class Dataset:
    """Partitions computed only when an action asks for them."""

    def map(self, f):
        raise NotImplementedError("todo: write map")

    def filter(self, f):
        raise NotImplementedError("todo: write filter")

    def flat_map(self, f):
        raise NotImplementedError("todo: write flat_map")

    def cache(self):
        raise NotImplementedError("todo: write cache")

    def explain(self):
        raise NotImplementedError("todo: write explain")

    def glom(self):
        raise NotImplementedError("todo: write glom")

    def collect(self):
        raise NotImplementedError("todo: write collect")

    def count(self):
        raise NotImplementedError("todo: write count")

    def take(self, n):
        raise NotImplementedError("todo: write take")
