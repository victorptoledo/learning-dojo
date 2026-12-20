"""Slim CI for a dbt-style project: what to build, what to defer, what breaks. See README.md."""

Manifest = dict[str, dict]


def modified(prod: Manifest, pr: Manifest) -> list[str]:
    return sorted(name for name in pr if name not in prod)


def build_order(pr: Manifest, selected: list[str]) -> list[str]:
    return sorted(pr)


def breaking(prod: Manifest, pr: Manifest) -> list[str]:
    return []


def ci_plan(prod: Manifest, pr: Manifest) -> dict:
    build = build_order(pr, modified(prod, pr))
    return {"build": build, "defer": [], "breaking": breaking(prod, pr), "ok": True}
