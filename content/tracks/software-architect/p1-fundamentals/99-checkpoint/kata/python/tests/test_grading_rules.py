from fitness.hexagonal_rules import violations


def test_a_clean_hexagon_has_no_violations():
    graph = {
        "a.domain.loan": {"datetime"},
        "a.domain.loans": {"a.domain.loan"},
        "a.application.borrow": {"a.domain.loans", "datetime"},
        "a.adapters.mem_loans": {"a.domain.loans", "ambient"},
        "a.app": {"a.adapters.mem_loans", "a.application.borrow", "ambient"},
    }
    assert violations(graph, "a") == []


def test_the_domain_uses_neither_the_application_nor_the_outer_ring():
    graph = {
        "a.domain.policy": {
            "a.application.borrow",
            "a.adapters.db.mem_loans",
            "a.app",
            "a.domain.loan",
        }
    }
    assert violations(graph, "a") == [
        "a.domain.policy -> a.adapters.db.mem_loans",
        "a.domain.policy -> a.app",
        "a.domain.policy -> a.application.borrow",
    ]


def test_the_application_uses_no_adapter_and_not_the_composition_root():
    graph = {
        "a.application.borrow": {"a.adapters.console", "a.library", "a.domain.loan"},
        "a.application.sub.give_back": {"a.adapters.mem_loans"},
    }
    assert violations(graph, "a") == [
        "a.application.borrow -> a.adapters.console",
        "a.application.borrow -> a.library",
        "a.application.sub.give_back -> a.adapters.mem_loans",
    ]


def test_the_core_does_not_touch_the_console_or_the_clock():
    graph = {
        "a.domain.policy": {"ambient"},
        "a.application.borrow": {"ambient", "dataclasses"},
        "a.app": {"ambient"},
    }
    assert violations(graph, "a") == [
        "a.application.borrow -> ambient",
        "a.domain.policy -> ambient",
    ]


def test_only_modules_directly_in_the_root_are_the_composition_root():
    graph = {
        "a.application.borrow": {"a.domain.loan", "a.domainextra.thing", "b.other", "a.domain"},
        "a.domain.loan": {"a.domain.sub.money"},
    }
    assert violations(graph, "a") == []
