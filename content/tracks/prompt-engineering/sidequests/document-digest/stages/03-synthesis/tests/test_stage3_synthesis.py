"""Stage 3 contract: merge facts from all chunks, then demand an answer that cites them."""

from digest import (
    SYNTH_INSTRUCTIONS,
    check_citations,
    claim_key,
    merge_facts,
    synthesis_prompt,
)


def fact(claim, chunk, quote="q"):
    return {"claim": claim, "quote": quote, "chunk": chunk}


def test_claim_key():
    assert claim_key("  Rent is 900 Euros! ") == "rent is 900 euros"
    assert claim_key("Pets: allowed.") == claim_key("pets allowed")


def test_merge_keeps_the_first_and_collects_chunks():
    merged = merge_facts(
        [
            [fact("Rent is 900 euros.", 0, "Rent is 900"), fact("Pets allowed", 1)],
            [fact("rent is 900 euros", 1), fact("Pets: allowed!", 1)],
            [fact("Lease is one year", 2), fact("RENT IS 900 EUROS", 0)],
        ]
    )
    assert merged == [
        {"claim": "Rent is 900 euros.", "quote": "Rent is 900", "chunks": [0, 1]},
        {"claim": "Pets allowed", "quote": "q", "chunks": [1]},
        {"claim": "Lease is one year", "quote": "q", "chunks": [2]},
    ]
    assert merge_facts([]) == []


def test_synthesis_prompt_numbers_the_facts():
    facts = [
        {"claim": "Rent is 900 euros.", "chunks": [0, 1]},
        {"claim": "Pets allowed", "chunks": [1]},
    ]
    assert synthesis_prompt("How much is it?", facts) == (
        "<facts>\n[1] Rent is 900 euros. (chunks 0, 1)\n[2] Pets allowed (chunks 1)\n</facts>\n\n"
        "<question>\nHow much is it?\n</question>\n\n" + SYNTH_INSTRUCTIONS
    )


def test_check_citations():
    report = check_citations(
        "Rent is 900 euros [1]. Pets are allowed [2][5]! It is a nice place.", 3
    )
    assert report == {
        "cited": [1, 2],
        "invalid": [5],
        "uncited": ["It is a nice place."],
        "coverage": 0.67,
    }


def test_a_fully_cited_answer():
    report = check_citations(
        "The rent is 900 euros [1][2]. Pets need a deposit [3].", 3
    )
    assert report == {"cited": [1, 2, 3], "invalid": [], "uncited": [], "coverage": 1.0}
    assert check_citations("", 0) == {
        "cited": [],
        "invalid": [],
        "uncited": [],
        "coverage": 0.0,
    }
