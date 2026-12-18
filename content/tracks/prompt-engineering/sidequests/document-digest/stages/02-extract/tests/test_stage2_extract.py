"""Stage 2 contract: ask each chunk for facts with quotes, and keep only the quotes that are real."""

import pytest

from digest import (
    EXTRACT_INSTRUCTIONS,
    chunk,
    extraction_prompt,
    parse_json_reply,
    validate_facts,
)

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


def test_validate_facts_keeps_real_quotes():
    reply = {
        "facts": [
            {
                "claim": "Pets are allowed",
                "quote": "Pets are   allowed\nwith a deposit.",
            },
            {"claim": "Cats are free", "quote": "Cats are free of charge."},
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
    assert rejected == [(1, "quote not found"), (2, "shape"), (3, "shape")]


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
