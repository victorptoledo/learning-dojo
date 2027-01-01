"""The shop's fitness functions: see the README for the three rules."""


def violations(graph: dict[str, set[str]]) -> list[str]:
    """Every violation in a graph from `import_graph.scan`, sorted."""
    found = []
    for module, targets in graph.items():
        is_root = module == "shop.app"
        for target in targets:
            use = f"{module} -> {target}"
            if _in(target, "legacy") and not is_root and not _in(module, "shop.pricing.legacy"):
                found.append(f"legacy: {use}")
            if _in(module, "shop.pricing.modern") and (
                _in(target, "shop.pricing.legacy") or _in(target, "shop.pricing.strangler")
            ):
                found.append(f"modern: {use}")
            if (
                not is_root
                and not _in(module, "shop.pricing")
                and _in(target, "shop.pricing")
                and not _in(target, "shop.pricing.api")
            ):
                found.append(f"api: {use}")
    return sorted(found)


def _in(module: str, package: str) -> bool:
    return module == package or module.startswith(package + ".")
