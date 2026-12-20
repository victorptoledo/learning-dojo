"""A data platform's control plane: assets, runs, observability, cost and data products. See README.md."""

import math
import statistics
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


def run(platform, plan, execute, state, today, clock=0, max_retries=2, backoff=60):
    """Runs the plan in order with retries; returns (results, clock). Successes are recorded in `state`."""
    results, failed = [], set()
    for name, partition in plan:
        key = (name, partition)
        if any(u in failed for u in platform.upstream_keys(name, partition, today)):
            failed.add(key)
            results.append(
                {
                    "asset": name,
                    "partition": partition,
                    "status": "upstream_failed",
                    "attempts": 0,
                }
            )
            continue
        attempt = 0
        while True:
            attempt += 1
            clock += 1
            try:
                ok = execute(name, partition, attempt)
            except Exception:  # noqa: BLE001 - any error from a task is a failed attempt
                ok = False
            if ok:
                state[key] = clock
                status = "success"
                break
            if attempt > max_retries:
                failed.add(key)
                status = "failed"
                break
            clock += backoff * 2 ** (attempt - 1)
        results.append(
            {
                "asset": name,
                "partition": partition,
                "status": status,
                "attempts": attempt,
            }
        )
    return results, clock


def summarize(results):
    counts = {"success": 0, "failed": 0, "upstream_failed": 0}
    for result in results:
        counts[result["status"]] += 1
    counts["retries"] = sum(max(r["attempts"] - 1, 0) for r in results)
    return counts


def volume_anomalies(counts, window=7, threshold=3.5):
    """(index, count, score) of the days whose robust z-score against the previous `window` days passes threshold."""
    found = []
    for i in range(window, len(counts)):
        history = counts[i - window : i]
        median = statistics.median(history)
        mad = statistics.median(abs(h - median) for h in history)
        if mad == 0:
            score = (
                0.0
                if counts[i] == median
                else math.copysign(math.inf, counts[i] - median)
            )
        else:
            score = round(0.6745 * (counts[i] - median) / mad, 2)
        if abs(score) > threshold:
            found.append((i, counts[i], score))
    return found


def schema_drift(old, new):
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    retyped = sorted(
        (c, old[c], new[c]) for c in set(old) & set(new) if old[c] != new[c]
    )
    return {
        "added": added,
        "removed": removed,
        "retyped": retyped,
        "breaking": bool(removed or retyped),
    }


def psi(expected, actual):
    """Population stability index between two histograms (bucket -> count)."""
    buckets = sorted(set(expected) | set(actual))
    e_total, a_total = sum(expected.values()), sum(actual.values())
    if not e_total or not a_total:
        raise ValueError("empty histogram")
    total = 0.0
    for bucket in buckets:
        e = max(expected.get(bucket, 0) / e_total, 1e-4)
        a = max(actual.get(bucket, 0) / a_total, 1e-4)
        total += (a - e) * math.log(a / e)
    return round(total, 4)


def drift_level(value):
    if value < 0.1:
        return "stable"
    if value < 0.25:
        return "moderate"
    return "significant"


MIB, GIB, TIB = 2**20, 2**30, 2**40


def billed_bytes(scanned):
    """On-demand billing: rounded up to a whole MiB, at least 10 MiB, nothing for a query that read nothing."""
    if scanned == 0:
        return 0
    return max(math.ceil(scanned / MIB) * MIB, 10 * MIB)


def query_cost(scanned, price_per_tib):
    return billed_bytes(scanned) / TIB * price_per_tib


def cost_by_team(queries, price_per_tib):
    totals = {}
    for q in queries:
        totals[q["team"]] = totals.get(q["team"], 0.0) + query_cost(
            q["bytes"], price_per_tib
        )
    return {
        team: round(cost, 2)
        for team, cost in sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    }


def unused_tables(tables, queries, today, days=90):
    since = today - timedelta(days=days)
    read = {q["table"] for q in queries if q["day"] > since}
    return sorted(name for name in tables if name not in read)


def storage_cost(tables, names, price_per_gib_month):
    return round(sum(tables[n]["bytes"] for n in names) / GIB * price_per_gib_month, 2)


def pricing_choice(monthly_bytes, price_per_tib, slots, slot_hour_price, hours=730):
    on_demand = round(monthly_bytes / TIB * price_per_tib, 2)
    capacity = round(slots * slot_hour_price * hours, 2)
    return ("on_demand" if on_demand <= capacity else "capacity", on_demand, capacity)


BUMPS = ["patch", "minor", "major"]


def _version(text):
    parts = text.split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        raise ValueError(f"not a version: {text!r}")
    return tuple(int(p) for p in parts)


def required_bump(old_schema, new_schema):
    drift = schema_drift(old_schema, new_schema)
    if drift["breaking"]:
        return "major"
    return "minor" if drift["added"] else "patch"


def check_release(old, new):
    before, after = _version(old["version"]), _version(new["version"])
    if after <= before:
        raise ValueError("the version must grow")
    declared = (
        "major"
        if after[0] > before[0]
        else "minor"
        if after[1] > before[1]
        else "patch"
    )
    required = required_bump(old["schema"], new["schema"])
    return {
        "required": required,
        "declared": declared,
        "ok": BUMPS.index(declared) >= BUMPS.index(required),
    }


def migration_status(consumers, latest_major, sunset, today):
    migrated = sorted(c for c, major in consumers.items() if major >= latest_major)
    pending = sorted(c for c, major in consumers.items() if major < latest_major)
    return {
        "migrated": migrated,
        "pending": pending,
        "overdue": pending if today > sunset else [],
        "can_retire": not pending,
    }


def review_products(products):
    names = {p["name"] for p in products}
    issues = []
    for p in products:
        if not p.get("owner"):
            issues.append((p["name"], "no-owner"))
        if not p.get("consumers"):
            issues.append((p["name"], "no-consumers"))
        for source in p.get("inputs", []):
            if source not in names:
                issues.append((p["name"], f"unknown-input:{source}"))
        if not p.get("slo"):
            issues.append((p["name"], "no-slo"))
    return sorted(issues)
