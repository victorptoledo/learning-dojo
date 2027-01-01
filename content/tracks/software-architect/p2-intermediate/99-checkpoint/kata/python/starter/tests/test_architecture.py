from fitness.import_graph import scan


def uses(user: str, *used: str) -> list[str]:
    """The uses in the rentals from one package to others."""
    return [
        f"{module} -> {target}"
        for module, targets in scan("rentals").items()
        for target in targets
        if module.startswith(user) and target.startswith(used)
    ]


def test_structure_only_the_anti_corruption_layer_speaks_to_the_crm():
    assert uses("rentals.booking.domain", "legacy") == []


def test_structure_booking_uses_only_billings_api():
    assert uses("rentals.booking", "rentals.billing.internal") == []
