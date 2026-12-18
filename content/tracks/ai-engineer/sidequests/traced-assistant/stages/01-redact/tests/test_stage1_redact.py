"""Stage 1 contract: emails, card numbers and phone numbers never reach the model."""

from assistant import luhn_ok, redact, restore


def test_luhn():
    assert luhn_ok("4111111111111111")
    assert luhn_ok("79927398713")
    assert not luhn_ok("4111111111111112")
    assert not luhn_ok("41111111111a1111")
    assert not luhn_ok("")


def test_emails_become_numbered_placeholders():
    text, mapping = redact("Write to Ana.Ribeiro@example.com or ops@help.example.org")
    assert text == "Write to <EMAIL_1> or <EMAIL_2>"
    assert mapping == {
        "<EMAIL_1>": "Ana.Ribeiro@example.com",
        "<EMAIL_2>": "ops@help.example.org",
    }


def test_the_same_value_keeps_its_placeholder():
    text, mapping = redact("ana@example.com, ANA@example.com and bob@example.com")
    assert text == "<EMAIL_1>, <EMAIL_1> and <EMAIL_2>"
    assert mapping["<EMAIL_1>"] == "ana@example.com"


def test_card_numbers_pass_the_luhn_check():
    text, mapping = redact(
        "Card 4111 1111 1111 1111 was charged; order 4111111111111112 was not"
    )
    assert text == "Card <CARD_1> was charged; order 4111111111111112 was not"
    assert mapping == {"<CARD_1>": "4111 1111 1111 1111"}


def test_phone_numbers_have_9_to_15_digits():
    text, mapping = redact(
        "Call +44 20 7946 0958 or 912-345-678, ticket 12345, year 2026"
    )
    assert text == "Call <PHONE_1> or <PHONE_2>, ticket 12345, year 2026"
    assert mapping == {"<PHONE_1>": "+44 20 7946 0958", "<PHONE_2>": "912-345-678"}


def test_the_same_number_written_differently_is_one_placeholder():
    text, _ = redact("912 345 678 / 912-345-678")
    assert text == "<PHONE_1> / <PHONE_1>"


def test_kinds_are_numbered_separately():
    text, mapping = redact("me@x.io paid with 5555555555554444 from 913 000 111")
    assert text == "<EMAIL_1> paid with <CARD_1> from <PHONE_1>"
    assert len(mapping) == 3


def test_restore_puts_the_values_back():
    text, mapping = redact("Refund ana@example.com on 4111-1111-1111-1111")
    assert (
        restore(f"Done: {text}", mapping)
        == "Done: Refund ana@example.com on 4111-1111-1111-1111"
    )


def test_restore_leaves_unknown_placeholders_and_text_alone():
    assert (
        restore("Hi <EMAIL_2>, see <NAME_1>", {"<EMAIL_1>": "a@b.co"})
        == "Hi <EMAIL_2>, see <NAME_1>"
    )


def test_text_without_pii_is_unchanged():
    assert redact("How do I reset my lamp?") == ("How do I reset my lamp?", {})
