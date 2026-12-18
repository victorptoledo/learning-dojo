"""Stage 2 contract: answers grounded in retrieved chunks, one repair, and a refusal."""

import json

from assistant import REFUSAL, Grounded, build_prompt, check_reply

CHUNKS = [
    ("refunds#1", "Refunds take 5 days."),
    ("shipping#2", "Parcels ship in 48 hours."),
]


def retriever(question):
    return CHUNKS if "nothing" not in question else []


class Scripted:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.prompts = []

    def __call__(self, prompt):
        self.prompts.append(prompt)
        return self.replies.pop(0)


def reply(answer, citations):
    return json.dumps({"answer": answer, "citations": citations})


def test_the_prompt_lists_the_sources_by_id():
    prompt = build_prompt("When?", CHUNKS)
    assert "[refunds#1] Refunds take 5 days." in prompt
    assert "[shipping#2] Parcels ship in 48 hours." in prompt
    assert prompt.endswith("Question: When?")


def test_check_reply_names_the_problem():
    known = {"refunds#1"}
    assert check_reply(reply(" Five days. ", ["refunds#1"]), known) == (
        "Five days.",
        ["refunds#1"],
        None,
    )
    assert check_reply("Sure! Five days.", known)[2] == "not valid JSON"
    assert check_reply("[1, 2]", known)[2] == "not valid JSON"
    assert check_reply(reply("", ["refunds#1"]), known)[2] == "missing answer"
    assert check_reply(reply("x", []), known)[2] == "citations must be a non-empty list"
    assert (
        check_reply(json.dumps({"answer": "x"}), known)[2]
        == "citations must be a non-empty list"
    )
    assert check_reply(reply("x", ["faq#9"]), known)[2] == "unknown citation: faq#9"


def test_a_valid_answer_is_returned():
    model = Scripted(reply("Refunds take 5 days.", ["refunds#1"]))
    answer = Grounded(model, retriever).answer("How long is a refund?")
    assert (answer.text, answer.citations, answer.status) == (
        "Refunds take 5 days.",
        ["refunds#1"],
        "ok",
    )
    assert len(model.prompts) == 1


def test_pii_never_reaches_the_model_and_comes_back_in_the_answer():
    model = Scripted(reply("We wrote to <EMAIL_1> about the refund.", ["refunds#1"]))
    answer = Grounded(model, retriever).answer("Refund for ana@example.com please")
    assert "ana@example.com" not in model.prompts[0]
    assert "Question: Refund for <EMAIL_1> please" in model.prompts[0]
    assert answer.text == "We wrote to ana@example.com about the refund."


def test_one_repair_with_the_problem():
    model = Scripted("Five days!", reply("Five days.", ["refunds#1"]))
    grounded = Grounded(model, retriever)
    answer = grounded.answer("How long is a refund?")
    assert answer.status == "repaired"
    assert model.prompts[1].startswith(model.prompts[0])
    assert model.prompts[1].endswith(
        "Your previous reply was invalid: not valid JSON. Reply with JSON only."
    )
    assert [p for p, _ in grounded.calls] == model.prompts


def test_an_unknown_citation_twice_is_a_refusal():
    model = Scripted(reply("Ten days.", ["faq#1"]), reply("Ten days.", ["faq#1"]))
    answer = Grounded(model, retriever).answer("How long?")
    assert (answer.text, answer.citations, answer.status) == (REFUSAL, [], "refused")
    assert "unknown citation: faq#1" in model.prompts[1]


def test_no_chunks_means_no_model_call():
    model = Scripted()
    answer = Grounded(model, retriever).answer("nothing matches this")
    assert answer.status == "refused"
    assert model.prompts == []
