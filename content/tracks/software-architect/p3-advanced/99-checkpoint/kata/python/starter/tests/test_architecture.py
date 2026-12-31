from fitness.import_graph import scan


def uses(user: str, used: str) -> list[str]:
    """The uses in the travel app from one package to another."""
    return [
        f"{module} -> {target}"
        for module, targets in scan("travel").items()
        for target in targets
        if module.startswith(user) and target.startswith(used)
    ]


def test_structure_the_domain_does_not_know_the_messages():
    assert uses("travel.domain", "travel.messaging") == []


def test_structure_the_saga_does_not_know_the_adapters():
    assert uses("travel.application", "travel.adapters") == []
