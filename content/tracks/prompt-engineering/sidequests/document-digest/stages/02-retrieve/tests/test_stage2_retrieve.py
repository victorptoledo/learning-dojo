"""Stage 2 contract: pick the chunks worth asking, in an order the model reads well, and ask them for facts."""

import pytest

from digest import (
    EXTRACT_INSTRUCTIONS,
    attention_order,
    chunk,
    extraction_prompt,
    parse_json_reply,
    rank_chunks,
    select_chunks,
    terms,
    validate_facts,
)

LEASE = [
    {"index": i, "start": 0, "end": 0, "text": text}
    for i, text in enumerate(
        [
            "Rent is 900 euros a month, paid on the first day of the month.",
            "Pets are allowed with a deposit of 300 euros. Cats and small dogs only.",
            "The lease lasts one year and renews unless either side gives notice.",
            "A deposit of two months of rent is paid before moving in.",
            "Noise after 22:00 is not allowed in the building.",
        ]
    )
]


def test_terms_drop_case_punctuation_and_stop_words():
    assert terms("How much is the Rent, per month?") == ["much", "rent", "month"]
    assert terms("22:00 after_hours") == ["22", "00", "after_hours"]


def test_bm25_ranks_every_chunk():
    assert rank_chunks(LEASE, "Is a deposit needed for my cats?") == [
        (1, 2.1666),
        (3, 0.9372),
        (0, 0.0),
        (2, 0.0),
        (4, 0.0),
    ]
    assert rank_chunks(LEASE, "How much is the rent per month?")[:2] == [(0, 2.8813), (3, 0.9372)]
    assert rank_chunks([], "rent") == []


def test_the_middle_gets_the_weakest():
    assert attention_order(list("abcdefg")) == list("acegfdb")
    assert attention_order(["a", "b"]) == ["a", "b"]
    assert attention_order([]) == []


def test_select_keeps_the_best_that_score():
    picked = select_chunks(LEASE, "rent deposit euros allowed", top=4)
    assert [part["index"] for part in picked] == [1, 0, 4, 3]
    assert [p["index"] for p in select_chunks(LEASE, "Is a deposit needed for my cats?")] == [1, 3]
    assert select_chunks(LEASE, "parking") == []

PART = {
    "index": 2,
    "start": 56,
    "end": 115,
    "text": "Pets are allowed with a deposit.\n\nThe lease lasts one year.",
}


def test_the_extraction_prompt():
    assert extraction_prompt(PART, "Can I keep a cat?") == (
        '<document index="2" start="56">\n'
        "Pets are allowed with a deposit.\n\nThe lease lasts one year.\n"
        "</document>\n\n"
        "<question>\nCan I keep a cat?\n</question>\n\n" + EXTRACT_INSTRUCTIONS
    )
    assert "word for word" in EXTRACT_INSTRUCTIONS


@pytest.mark.parametrize(
    ("reply", "expected"),
    [
        ('{"facts": []}', {"facts": []}),
        (
            'Sure!\n```json\n{"facts": [{"claim": "a {b}", "quote": "x"}]}\n```',
            {"facts": [{"claim": "a {b}", "quote": "x"}]},
        ),
        (
            'Here: {"facts": [], "note": "use {braces} \\" here"} ok',
            {"facts": [], "note": 'use {braces} " here'},
        ),
        ('```\n{"facts": [1]}\n```', {"facts": [1]}),
        ('Not this {broken json} but this {"facts": []}', {"facts": []}),
    ],
)
def test_parse_json_reply(reply, expected):
    assert parse_json_reply(reply) == expected


def test_no_json_at_all():
    with pytest.raises(ValueError):
        parse_json_reply("I could not find anything.")
    with pytest.raises(ValueError):
        parse_json_reply("[1, 2, 3]")


def test_validate_facts_keeps_well_formed_facts():
    reply = {
        "facts": [
            {
                "claim": "Pets are allowed",
                "quote": "Pets are   allowed\nwith a deposit.",
            },
            {"claim": "Cats are free", "quote": 7},
            {"claim": "", "quote": "The lease"},
            "a string",
            {"claim": "One year lease", "quote": "lasts one year"},
        ]
    }
    kept, rejected = validate_facts(reply, PART)
    assert kept == [
        {
            "claim": "Pets are allowed",
            "quote": "Pets are   allowed\nwith a deposit.",
            "chunk": 2,
        },
        {"claim": "One year lease", "quote": "lasts one year", "chunk": 2},
    ]
    assert rejected == [(1, "shape"), (2, "shape"), (3, "shape")]


def test_facts_must_be_a_list():
    with pytest.raises(ValueError):
        validate_facts({"facts": "none"}, PART)
    with pytest.raises(ValueError):
        validate_facts({}, PART)


def test_a_whole_document_round_trip():
    text = "Rent is 900 euros.\n\nPets are allowed with a deposit."
    parts = chunk(text, max_tokens=8, overlap=0)
    replies = [
        '{"facts": [{"claim": "Rent 900", "quote": "Rent is 900 euros."}]}',
        '{"facts": []}',
    ]
    facts = [
        validate_facts(parse_json_reply(r), p)[0]
        for r, p in zip(replies, parts, strict=True)
    ]
    assert facts == [
        [{"claim": "Rent 900", "quote": "Rent is 900 euros.", "chunk": 0}],
        [],
    ]
