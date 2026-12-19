"""Stage 2 contract: score notes for a question and fit the best ones in a token budget."""

from datetime import UTC, datetime, timedelta

import pytest
from memory import (
    Memory,
    estimate_tokens,
    note_line,
    ranked,
    recall,
    render_notes,
    score,
    words,
)

NOW = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)


def support_memory():
    memory = Memory()
    add = memory.remember
    add(
        "customer.plan",
        "On the Team plan, billed yearly, for twelve seats.",
        kind="fact",
        importance=4,
        at=NOW - timedelta(days=2),
        source="c1",
    )
    add(
        "customer.invoice-email",
        "Invoices go to the finance team.",
        kind="fact",
        importance=3,
        at=NOW - timedelta(days=60),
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
        "Uses a <Brother> printer & scanner.",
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
    add(
        "task.old",
        "Call back about the plan.",
        kind="task",
        importance=5,
        at=NOW - timedelta(days=20),
        source="c0",
    )
    return memory


def test_words_drop_case_punctuation_and_stop_words():
    assert words("How do I change MY plan, billed-yearly?") == {
        "change",
        "plan",
        "billed",
        "yearly",
    }


def test_note_lines_are_escaped_and_dated():
    memory = support_memory()
    printer = memory.get("device.printer", now=NOW)
    assert (
        note_line(printer)
        == '<note key="device.printer" kind="fact" date="2026-05-31">Uses a &lt;Brother&gt; printer &amp; scanner.</note>'
    )
    assert render_notes([]) == ""
    assert render_notes([printer]) == "<memory>\n" + note_line(printer) + "\n</memory>"
    assert estimate_tokens("abcde") == 2


def test_score_combines_overlap_importance_and_age():
    memory = support_memory()
    plan = memory.get("customer.plan", now=NOW)
    assert score(plan, "change my yearly plan", NOW) == pytest.approx(
        2 * 4 * 0.5 ** (2 / 30)
    )
    assert score(plan, "printer jam", NOW) == 0
    language = memory.get("pref.language", now=NOW)
    assert score(language, "printer jam", NOW) == pytest.approx(1 * 5 * 0.5**3), (
        "a preference always counts once"
    )
    invoice = memory.get("customer.invoice-email", now=NOW)
    assert score(invoice, "invoice email", NOW) == pytest.approx(2 * 3 * 0.25), (
        "the words of the key count"
    )
    assert score(plan, "plan", NOW, half_life=timedelta(days=2)) == pytest.approx(
        4 * 0.5
    )


def test_ranked_leaves_out_expired_and_unrelated_notes():
    memory = support_memory()
    keys = [n.key for n in ranked(memory, "refund for the yearly plan", NOW)]
    assert keys == ["task.refund", "customer.plan", "pref.language"]


def test_recall_fits_the_budget_and_stops_at_the_first_note_that_does_not():
    memory = support_memory()
    query = "refund for the yearly plan"
    costs = [estimate_tokens(note_line(n)) for n in ranked(memory, query, NOW)]
    assert [n.key for n in recall(memory, query, NOW, sum(costs))] == [
        "task.refund",
        "customer.plan",
        "pref.language",
    ]
    assert [n.key for n in recall(memory, query, NOW, sum(costs) - 1)] == [
        "task.refund",
        "customer.plan",
    ]
    assert costs[1] > costs[2]
    skip = recall(memory, query, NOW, costs[0] + costs[2])
    assert [n.key for n in skip] == ["task.refund"], "never skip ahead"
    assert recall(memory, query, NOW, 0) == []


def test_ties_go_by_key():
    memory = Memory()
    for key in ["b.note", "a.note", "c.note"]:
        memory.remember(
            key, "same words here", kind="fact", importance=1, at=NOW, source="x"
        )
    assert [n.key for n in recall(memory, "same words", NOW, 1000)] == [
        "a.note",
        "b.note",
        "c.note",
    ]
