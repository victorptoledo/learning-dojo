"""Stage 4 contract: a cheap model votes first, a large one answers only when it must, within a cost cap."""

from fakes import Scripted
from flows import Answer, answer


def tagged(*texts):
    return Scripted(*[f"<answer>{text}</answer>" for text in texts])


def disagreeing():
    """Four different answers: with one sample left, nothing can reach 3 votes, so the vote stops at 4."""
    return tagged("a", "b", "c", "d")


def test_an_agreeing_small_model_never_reaches_the_large_one():
    small, large = tagged("4", "4", "4"), Scripted()
    assert answer(small, large, "sys", "2 + 2?") == Answer("4", "small", 3)
    assert large.calls == []


def test_without_agreement_the_large_model_answers_once():
    large = Scripted("Thinking...\n<answer> Lisbon </answer>")
    assert answer(disagreeing(), large, "sys", "capital?") == Answer("lisbon", "large", 4 + 10)
    assert large.calls == [("sys", "capital?")]


def test_the_cost_counts_every_small_sample_taken():
    small, large = tagged("a", "b", "a", "b", "c"), Scripted("<answer>x</answer>")
    assert answer(small, large, "s", "u", samples=5, needed=3).cost == 5 + 10


def test_a_large_reply_without_an_answer_is_no_answer_but_still_costs():
    assert answer(disagreeing(), Scripted("I am not sure."), "s", "u") == Answer(None, "large", 14)


def test_the_cost_cap_keeps_the_large_model_out():
    large = Scripted()
    assert answer(disagreeing(), large, "s", "u", max_cost=13) == Answer(None, "small", 4)
    assert large.calls == []


def test_a_cap_that_fits_lets_it_in():
    large = Scripted("<answer>z</answer>")
    assert answer(disagreeing(), large, "s", "u", max_cost=14) == Answer("z", "large", 14)


def test_the_vote_settings_are_passed_through():
    small, large = tagged("y", "y"), Scripted()
    assert answer(small, large, "s", "u", samples=3, needed=2) == Answer("y", "small", 2)
