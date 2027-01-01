from collections.abc import Callable

from grading_graph import scan


def uses(users: Callable[[str], bool], forbidden: Callable[[str], bool]) -> list[str]:
    graph = scan("rentals")
    assert "rentals.booking.domain.booking_service" in graph, "the scan found no rental modules"
    return [
        f"{module} -> {target}"
        for module, targets in graph.items()
        for target in targets
        if users(module) and forbidden(target)
    ]


def test_structure_only_the_acl_and_the_root_use_the_legacy_crm():
    assert (
        uses(
            lambda module: not module.startswith(("rentals.booking.acl", "rentals.app")),
            lambda target: target.startswith("legacy"),
        )
        == []
    )


def test_structure_the_booking_domain_knows_neither_the_acl_nor_billings_insides():
    assert (
        uses(
            lambda module: module.startswith("rentals.booking.domain"),
            lambda target: (
                target.startswith(("rentals.booking.acl", "rentals.billing"))
                and not f"{target}.".startswith("rentals.billing.api.")
            ),
        )
        == []
    )


def test_structure_billing_knows_nothing_of_booking():
    assert (
        uses(
            lambda module: module.startswith("rentals.billing"),
            lambda target: target.startswith("rentals.booking"),
        )
        == []
    )
