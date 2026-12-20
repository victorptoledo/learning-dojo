"""Stage 4 contract: measure whether the memory answers the questions that matter, and at what budget."""

from datetime import UTC, datetime, timedelta

import pytest
from memory import (
    Memory,
    Probe,
    budget_for,
    coverage,
    estimate_tokens,
    missing,
    note_line,
    ranked,
    report,
    smallest_budget,
)

NOW = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)


def memory():
    m = Memory()
    add = m.remember
    add(
        "customer.plan",
        "On the Team plan, billed yearly.",
        kind="fact",
        importance=4,
        at=NOW - timedelta(days=2),
        source="c1",
    )
    add(
        "pref.language",
        "Prefers answers in Portuguese.",
        kind="preference",
        importance=5,
        at=NOW - timedelta(days=90),
        source="c2",
    )
    add(
        "device.printer",
        "Uses a Brother printer and scanner.",
        kind="fact",
        importance=2,
        at=NOW - timedelta(days=1),
        source="c3",
    )
    add(
        "task.refund",
        "Refund the yearly plan difference.",
        kind="task",
        importance=5,
        at=NOW - timedelta(days=1),
        source="c4",
    )
    return m


PROBES = (
    Probe("refund for my yearly plan", ("task.refund", "customer.plan")),
    Probe("printer scanner jam", ("device.printer", "pref.language")),
    Probe("which plan am I billed for", ("customer.plan",)),
)


def cost(m, key):
    return estimate_tokens(note_line(m.get(key, now=NOW)))


def test_missing_lists_the_needed_notes_left_out():
    m = memory()
    assert missing(m, PROBES[0], NOW, 10_000) == []
    assert missing(m, PROBES[0], NOW, cost(m, "task.refund")) == ["customer.plan"]
    assert missing(m, PROBES[0], NOW, 0) == ["task.refund", "customer.plan"]
    assert missing(m, Probe("plan", ("device.fax",)), NOW, 10_000) == ["device.fax"]


def test_coverage_is_the_share_of_probes_fully_answered():
    m = memory()
    assert coverage(m, PROBES, NOW, 10_000) == 1.0
    assert coverage(m, PROBES, NOW, 0) == 0.0
    assert coverage(m, PROBES, NOW, cost(m, "customer.plan")) == pytest.approx(1 / 3)
    with pytest.raises(ValueError, match="no probes"):
        coverage(m, [], NOW, 100)


def test_budget_for_a_probe_is_the_cost_down_to_its_last_needed_note():
    m = memory()
    order = [n.key for n in ranked(m, PROBES[1].query, NOW)]
    assert order == ["device.printer", "pref.language"]
    assert budget_for(m, PROBES[1], NOW) == cost(m, "device.printer") + cost(
        m, "pref.language"
    )
    assert budget_for(m, PROBES[2], NOW) == cost(m, "customer.plan")
    assert budget_for(m, Probe("plan", ("device.fax",)), NOW) is None
    assert budget_for(m, Probe("plan", ()), NOW) == 0


def test_smallest_budget_covers_every_probe_and_is_the_smallest():
    m = memory()
    best = smallest_budget(m, PROBES, NOW)
    assert coverage(m, PROBES, NOW, best) == 1.0
    assert coverage(m, PROBES, NOW, best - 1) < 1.0
    assert smallest_budget(m, PROBES + (Probe("fax", ("device.fax",)),), NOW) is None
    assert smallest_budget(m, (), NOW) == 0


def test_the_report_has_one_line_per_budget():
    m = memory()
    best = smallest_budget(m, PROBES, NOW)
    lines = report(m, PROBES, NOW, [0, best])
    assert lines == [
        "     0 tokens   0.0% missing: refund for my yearly plan | printer scanner jam | which plan am I billed for",
        f"{best:>6} tokens 100.0%",
    ]
