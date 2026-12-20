"""A data platform's control plane: assets, runs, observability, cost and data products. See README.md."""


class Asset:
    """A table the platform keeps up to date: unpartitioned, or one partition per day from `daily_from`."""

    def __init__(self, name, deps=(), daily_from=None):
        self.name = name
        self.deps = list(deps)
        self.daily_from = daily_from

    def partitions(self, today):
        raise NotImplementedError("todo: write partitions")


class Platform:
    def __init__(self, assets):
        raise NotImplementedError("todo: check the assets and order them")

    def upstream_keys(self, name, partition, today):
        raise NotImplementedError("todo: write upstream_keys")

    def plan(self, state, today):
        raise NotImplementedError("todo: write plan")
