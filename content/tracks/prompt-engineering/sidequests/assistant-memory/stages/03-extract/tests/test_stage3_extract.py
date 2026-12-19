"""Stage 3 contract: a metaprompt that turns a conversation into note changes, read defensively."""

from datetime import UTC, datetime, timedelta

from memory import (
    EXTRACT_PROMPT,
    Memory,
    Proposal,
    apply,
    note_line,
    parse_notes,
    render_extract_prompt,
)

NOW = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)


def test_the_metaprompt_holds_the_notes_and_the_escaped_cut_turns():
    memory = Memory()
    plan = memory.remember(
        "customer.plan", "Team plan.", kind="fact", importance=4, at=NOW, source="c1"
    )
    turns = [
        ("user", "My plan <b>changed</b> & I want a refund for " + "x" * 50),
        ("assistant", "Sure."),
    ]
    prompt = render_extract_prompt(turns, [plan], max_chars=40)
    assert prompt.startswith(EXTRACT_PROMPT.split("{notes}")[0])
    assert "<memory>\n" + note_line(plan) + "\n</memory>" in prompt
    assert len("My plan <b>changed</b> & I want a refund") == 40
    assert (
        '<turn role="user">My plan &lt;b&gt;changed&lt;/b&gt; &amp; I want a refund [truncated]</turn>\n<turn role="assistant">Sure.</turn>'
        in prompt
    )


def test_the_metaprompt_says_when_there_are_no_notes():
    prompt = render_extract_prompt([("user", "hi")], [], max_chars=100)
    assert "<notes>\n(none)\n</notes>" in prompt


def test_parse_reads_notes_and_forgets_in_any_attribute_order():
    reply = """Here are the changes.
<note key="customer.plan" kind="fact" importance="4">Moved to the &lt;Team&gt; plan.</note>
<note importance="5" kind="task" key="task.refund">
  Refund the difference.
</note>
<forget key="device.printer"/>
<forget key="device.fax" />"""
    proposals, problems = parse_notes(reply)
    assert problems == []
    assert proposals == [
        Proposal("customer.plan", "Moved to the <Team> plan.", "fact", 4),
        Proposal("task.refund", "Refund the difference.", "task", 5),
        Proposal("device.printer", None),
        Proposal("device.fax", None),
    ]


def test_bad_items_are_reported_and_the_rest_kept():
    reply = (
        '<note key="Bad Key" kind="fact" importance="3">x</note>'
        '<note key="a.b" kind="rumour" importance="9">y</note>'
        '<note key="c.d" kind="fact" importance="three">z</note>'
        '<note key="e.f" kind="fact" importance="2">kept</note>'
        '<forget key=""/>'
        '<note key="g.h" kind="fact" importance="2">never closed'
    )
    proposals, problems = parse_notes(reply)
    assert proposals == [Proposal("e.f", "kept", "fact", 2)]
    assert problems == [
        "item 1: bad key 'Bad Key'",
        "item 2: unknown kind 'rumour'; importance must be 1 to 5, got 9",
        "item 3: importance must be 1 to 5, got 'three'",
        "item 5: bad key ''",
        "item 6: the note is not closed",
    ]


def test_contact_details_are_redacted():
    reply = '<note key="customer.contact" kind="fact" importance="2">Reach Ana at ana.lima+work@example.com or +55 (11) 98765-4321.</note>'
    proposals, _ = parse_notes(reply)
    assert proposals[0].text == "Reach Ana at [email] or [phone]."


def test_apply_reports_what_changed():
    memory = Memory()
    memory.remember(
        "customer.plan",
        "Team plan.",
        kind="fact",
        importance=4,
        at=NOW - timedelta(days=1),
        source="c1",
    )
    memory.remember(
        "device.printer",
        "Brother printer.",
        kind="fact",
        importance=2,
        at=NOW - timedelta(days=1),
        source="c1",
    )
    changes = apply(
        memory,
        [
            Proposal("customer.plan", "Team plan.", "fact", 4),
            Proposal("customer.plan", "Business plan.", "fact", 4),
            Proposal("task.refund", "Refund the difference.", "task", 5),
            Proposal("device.printer", None),
            Proposal("device.fax", None),
        ],
        at=NOW,
        source="c2",
    )
    assert changes == [
        "unchanged customer.plan",
        "updated customer.plan",
        "added task.refund",
        "forgot device.printer",
        "missing device.fax",
    ]
    assert [n.text for n in memory.history("customer.plan")] == [
        "Team plan.",
        "Business plan.",
    ]
    assert memory.get("task.refund", now=NOW).source == "c2"
    assert memory.get("device.printer", now=NOW) is None


def test_a_conversation_round_trip_with_a_scripted_model():
    memory = Memory()
    memory.remember(
        "pref.language",
        "Prefers Portuguese.",
        kind="preference",
        importance=5,
        at=NOW - timedelta(days=9),
        source="c0",
    )
    seen = []

    def model(prompt):
        seen.append(prompt)
        return 'Changes:\n<note key="pref.language" kind="preference" importance="5">Prefers Portuguese.</note>\n<note key="customer.city" kind="fact" importance="2">Lives in Recife.</note>'

    prompt = render_extract_prompt(
        [("user", "Moved to Recife last month!")], memory.active(NOW), max_chars=200
    )
    proposals, problems = parse_notes(model(prompt))
    assert apply(memory, proposals, at=NOW, source="c5") == [
        "unchanged pref.language",
        "added customer.city",
    ]
    assert problems == []
    assert "Prefers Portuguese." in seen[0]
