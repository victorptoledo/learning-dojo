"""Stage 1 contract: split a long document into overlapping chunks on paragraph boundaries."""

import pytest

from digest import chunk, estimate_tokens, paragraphs, pieces

LEASE = "\n\n".join(
    [
        "The flat has two bedrooms.",
        "Rent is 900 euros a month.",
        "Pets are allowed with a deposit.",
        "The lease lasts one year.",
    ]
)


def test_paragraph_spans():
    text = "Alpha beta gamma.\n\nDelta epsilon zeta eta.\n\n  \n\nTheta iota kappa lambda mu.\n\nNu xi.\n"
    spans = paragraphs(text)
    assert spans == [(0, 17), (19, 42), (48, 75), (77, 83)]
    assert [text[s:e] for s, e in spans] == [
        "Alpha beta gamma.",
        "Delta epsilon zeta eta.",
        "Theta iota kappa lambda mu.",
        "Nu xi.",
    ]
    assert paragraphs("  \n\n ") == []
    assert paragraphs("one line\nstill the same paragraph") == [(0, 33)]


def test_a_paragraph_longer_than_the_budget_is_cut_at_spaces():
    text = "word " * 30
    assert [text[s:e] for s, e in pieces(text, 5)][:2] == [
        "word word word word",
        "word word word word",
    ]
    long = "Notice: " + "x" * 50
    assert [long[s:e] for s, e in pieces(long, 5)] == [
        "Notice:",
        "x" * 20,
        "x" * 20,
        "x" * 10,
    ]


def test_chunks_overlap_by_one_paragraph():
    chunks = chunk(LEASE, max_tokens=15)
    assert [c["text"] for c in chunks] == [
        "The flat has two bedrooms.\n\nRent is 900 euros a month.",
        "Rent is 900 euros a month.\n\nPets are allowed with a deposit.",
        "Pets are allowed with a deposit.\n\nThe lease lasts one year.",
    ]
    assert [(c["index"], c["start"], c["end"]) for c in chunks] == [
        (0, 0, 54),
        (1, 28, 88),
        (2, 56, 115),
    ]
    for c in chunks:
        assert LEASE[c["start"] : c["end"]] == c["text"]
        assert estimate_tokens(c["text"]) <= 15


def test_without_overlap_chunks_do_not_repeat():
    assert [(c["start"], c["end"]) for c in chunk(LEASE, max_tokens=15, overlap=0)] == [
        (0, 54),
        (56, 115),
    ]


def test_overlap_is_dropped_when_it_does_not_fit():
    text = "Alpha beta gamma.\n\nDelta epsilon zeta eta.\n\nTheta iota kappa lambda mu.\n\nNu xi."
    assert [c["text"] for c in chunk(text, max_tokens=10)] == [
        "Alpha beta gamma.",
        "Delta epsilon zeta eta.",
        "Theta iota kappa lambda mu.\n\nNu xi.",
    ]


def test_a_big_budget_gives_one_chunk_and_bad_arguments_fail():
    assert [c["text"] for c in chunk(LEASE)] == [LEASE]
    assert chunk("") == []
    with pytest.raises(ValueError):
        chunk(LEASE, max_tokens=0)
    with pytest.raises(ValueError):
        chunk(LEASE, overlap=-1)


def test_every_paragraph_is_in_some_chunk():
    text = "\n\n".join(
        f"Paragraph {i} says something about item {i * 7}." for i in range(40)
    )
    chunks = chunk(text, max_tokens=60, overlap=2)
    for s, e in paragraphs(text):
        assert any(c["start"] <= s and e <= c["end"] for c in chunks)
    assert all(estimate_tokens(c["text"]) <= 60 for c in chunks)
