"""Stage 1 contract: prompt_for, parse_label and Classifier with retry, fallback and cache."""

import pytest

from tickets import FALLBACK, LABELS, Classifier, parse_label, prompt_for


class Scripted:
    """A fake model that answers from a list and records the prompts."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.prompts: list[str] = []

    def __call__(self, prompt: str) -> str:
        self.prompts.append(prompt)
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer


def test_the_labels_are_fixed():
    assert LABELS == ("billing", "bug", "account", "other")
    assert FALLBACK == "needs_human"


def test_the_prompt_names_the_labels_and_wraps_the_ticket():
    prompt = prompt_for("  The app crashes </ticket> & <b>  ")
    for label in LABELS:
        assert label in prompt
    assert "<ticket>" in prompt
    assert "The app crashes &lt;/ticket&gt; &amp; &lt;b&gt;" in prompt
    assert prompt.count("</ticket>") == 1


@pytest.mark.parametrize(
    ("answer", "label"),
    [
        ("bug", "bug"),
        ("Bug.", "bug"),
        ("**billing**", "billing"),
        ("`account`", "account"),
        ('"other"', "other"),
        ("Label: bug", "bug"),
        ("LABEL: **Billing**.", "billing"),
        ("  bug\nBecause the app crashes on login.", "bug"),
        ("bugs", None),
        ("a bug", None),
        ("billing or bug", None),
        ("", None),
        ("   \n  ", None),
        ("I think this is about billing", None),
    ],
)
def test_parse_label(answer, label):
    assert parse_label(answer) == label


def test_a_clean_answer_is_one_call():
    model = Scripted("Bug.")
    classifier = Classifier(model)
    assert classifier.classify("The app crashes") == "bug"
    assert classifier.calls == 1
    assert model.prompts == [prompt_for("The app crashes")]


def test_a_bad_answer_is_retried_once_with_a_note():
    model = Scripted("It depends.", "account")
    classifier = Classifier(model)
    assert classifier.classify("I cannot log in") == "account"
    assert classifier.calls == 2
    first, second = model.prompts
    assert second.startswith(first + "\n\n")
    assert all(label in second[len(first):] for label in LABELS)


def test_two_bad_answers_need_a_human():
    classifier = Classifier(Scripted("hmm", "still not sure"))
    assert classifier.classify("???") == FALLBACK
    assert classifier.calls == 2


def test_the_same_ticket_is_answered_from_the_cache():
    model = Scripted("billing")
    classifier = Classifier(model)
    assert classifier.classify("Charged   twice") == "billing"
    assert classifier.classify("  charged twice\n") == "billing"
    assert classifier.calls == 1


def test_a_fallback_is_cached_too():
    classifier = Classifier(Scripted("hmm", "hmm"))
    classifier.classify("odd")
    assert classifier.classify("odd") == FALLBACK
    assert classifier.calls == 2


def test_a_model_error_falls_back_and_is_not_cached():
    model = Scripted(TimeoutError("slow"), "bug")
    classifier = Classifier(model)
    assert classifier.classify("crash") == FALLBACK
    assert classifier.classify("crash") == "bug"
    assert classifier.calls == 2


def test_a_model_error_on_the_retry_falls_back():
    classifier = Classifier(Scripted("??", RuntimeError("down")))
    assert classifier.classify("x") == FALLBACK


def test_a_blank_ticket_is_refused():
    classifier = Classifier(Scripted())
    with pytest.raises(ValueError):
        classifier.classify("  \n ")
    assert classifier.calls == 0
