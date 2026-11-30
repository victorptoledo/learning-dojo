"""Stage 3 contract: self-consistency votes that stop as soon as the result is settled."""

import pytest

from fakes import Scripted
from flows import Vote, vote


def answers(*texts):
    return Scripted(*[f"Let me think step by step...\n<answer>{text}</answer>" for text in texts])


def test_the_first_answer_to_reach_the_needed_votes_wins_and_sampling_stops():
    model = answers("42", "41", "42", "42", "41")
    assert vote(model, "sys", "What is 6 x 7?", samples=5, needed=3) == Vote("42", 3, 4)
    assert len(model.calls) == 4
    assert model.calls[0] == ("sys", "What is 6 x 7?")


def test_answers_are_compared_after_normalising_case_and_spaces():
    model = answers("  Paris ", "PARIS", "paris\n")
    assert vote(model, "s", "u") == Vote("paris", 3, 3)


def test_sampling_stops_when_nothing_can_reach_the_needed_votes():
    model = answers("a", "b", "c")
    # after three different answers one sample is left: no answer can reach 3
    assert vote(model, "s", "u", samples=4, needed=3) == Vote(None, 1, 3)


def test_all_samples_without_agreement_is_no_answer():
    model = answers("a", "b", "a", "b")
    assert vote(model, "s", "u", samples=4, needed=3) == Vote(None, 2, 4)


def test_replies_without_an_answer_tag_abstain():
    model = Scripted("I cannot tell.", "<answer>yes</answer>", "<answer> </answer>", "<answer>Yes</answer>",
                     "<answer>yes</answer>")
    assert vote(model, "s", "u", samples=5, needed=3) == Vote("yes", 3, 5)


def test_too_many_abstentions_stop_early():
    model = Scripted("no tag", "no tag", "no tag")
    assert vote(model, "s", "u", samples=5, needed=3) == Vote(None, 0, 3)


def test_the_first_answer_tag_is_the_one_counted():
    model = Scripted("<answer>a</answer> <answer>b</answer>")
    assert vote(model, "s", "u", samples=1, needed=1) == Vote("a", 1, 1)


def test_a_multi_line_answer_is_one_answer():
    model = answers("New\nYork", "new york")
    assert vote(model, "s", "u", samples=3, needed=2) == Vote("new york", 2, 2)


@pytest.mark.parametrize(("samples", "needed"), [(5, 0), (3, 4), (0, 0)])
def test_impossible_settings_are_refused(samples, needed):
    model = Scripted()
    with pytest.raises(ValueError):
        vote(model, "s", "u", samples=samples, needed=needed)
    assert model.calls == []
