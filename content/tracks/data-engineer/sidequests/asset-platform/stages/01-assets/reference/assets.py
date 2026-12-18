"""A data platform's control plane: assets, runs, observability, cost and data products. See README.md."""

from datetime import timedelta


class Asset:
    """A table the platform keeps up to date: unpartitioned, or one partition per day from `daily_from`."""

    def __init__(self, name, deps=(), daily_from=None):
        self.name = name
        self.deps = list(deps)
        self.daily_from = daily_from

    def partitions(self, today):
        """Every partition that should exist on `today`: whole days up to yesterday."""
        if self.daily_from is None:
            return [None]
        days = (today - self.daily_from).days
        return [
            (self.daily_from + timedelta(days=i)).isoformat()
            for i in range(max(days, 0))
        ]


class Platform:
    def __init__(self, assets):
        self.assets = {}
        for asset in assets:
            if asset.name in self.assets:
                raise ValueError(f"duplicate asset {asset.name!r}")
            self.assets[asset.name] = asset
        for asset in self.assets.values():
            for dep in asset.deps:
                if dep not in self.assets:
                    raise ValueError(f"{asset.name}: unknown asset {dep!r}")
                upstream = self.assets[dep]
                if (
                    asset.daily_from
                    and upstream.daily_from
                    and asset.daily_from < upstream.daily_from
                ):
                    raise ValueError(
                        f"{asset.name}: starts before its upstream {dep!r}"
                    )
        self.order = self._order()

    def _order(self):
        order, done, remaining = [], set(), dict(self.assets)
        while remaining:
            ready = sorted(
                name
                for name, asset in remaining.items()
                if all(d in done for d in asset.deps)
            )
            if not ready:
                raise ValueError("cycle between " + ", ".join(sorted(remaining)))
            order.append(ready[0])
            done.add(ready[0])
            del remaining[ready[0]]
        return order

    def upstream_keys(self, name, partition, today):
        keys = []
        for dep in self.assets[name].deps:
            upstream = self.assets[dep]
            if upstream.daily_from is None:
                keys.append((dep, None))
            elif partition is None:
                keys.extend((dep, p) for p in upstream.partitions(today))
            else:
                keys.append((dep, partition))
        return keys

    def plan(self, state, today):
        """The (asset, partition) keys to materialize, in order: missing, or older than something they read."""
        planned, in_plan = [], set()
        for name in self.order:
            for partition in self.assets[name].partitions(today):
                key = (name, partition)
                upstream = self.upstream_keys(name, partition, today)
                if key not in state or any(
                    u in in_plan or state[u] > state[key] for u in upstream
                ):
                    planned.append(key)
                    in_plan.add(key)
        return planned
