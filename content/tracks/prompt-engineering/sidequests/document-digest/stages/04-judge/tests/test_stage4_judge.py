"""Stage 4 contract: grade answers with a judge prompt, and measure how far to trust the judge."""

import pytest

from digest import (
    JUDGE_INSTRUCTIONS,
    cohen_kappa,
    judge_prompt,
    pairwise,
    pairwise_prompt,
    parse_scores,
    position_bias,
)

RUBRIC = {
    "faithful": "every claim is supported by the facts",
    "complete": "answers every part of the question",
}


def test_judge_prompt():
    assert judge_prompt("Rent?", "900 euros [1].", RUBRIC) == (
        "<question>\nRent?\n</question>\n\n<answer>\n900 euros [1].\n</answer>\n\n"
        "<criteria>\n- faithful: every claim is supported by the facts\n"
        "- complete: answers every part of the question\n</criteria>\n\n"
        + JUDGE_INSTRUCTIONS
    )


def test_parse_scores_accepts_the_usual_variations():
    assert parse_scores("faithful: 5\ncomplete: 3", RUBRIC) == {
        "faithful": 5,
        "complete": 3,
    }
    assert parse_scores(
        "Here you go.\n- **Complete**: 2/5\n* Faithful: **4**\n", RUBRIC
    ) == {"faithful": 4, "complete": 2}


def test_parse_scores_refuses_missing_or_out_of_range():
    with pytest.raises(ValueError, match="missing scores: complete"):
        parse_scores("faithful: 5\ncomplete: 7", RUBRIC)
    with pytest.raises(ValueError, match="faithful, complete"):
        parse_scores("great answer", RUBRIC)


def test_cohen_kappa():
    assert cohen_kappa(["y", "y", "n", "n", "y"], ["y", "n", "n", "n", "y"]) == 0.615
    assert cohen_kappa(["y", "n"], ["y", "n"]) == 1.0
    assert cohen_kappa(["y", "y"], ["y", "y"]) == 1.0
    assert cohen_kappa(["y", "n", "y", "n"], ["n", "y", "n", "y"]) == -1.0
    with pytest.raises(ValueError):
        cohen_kappa(["y"], [])


def biased_judge(prompt):
    return "1"


def fair_judge(prompt):
    first = prompt.split("<answer_1>\n")[1].split("\n</answer_1>")[0]
    return "1" if "[1]" in first else "2"


def test_pairwise_prompt():
    assert pairwise_prompt("Q", "a", "b").startswith(
        "<question>\nQ\n</question>\n\n<answer_1>\na\n</answer_1>\n\n<answer_2>\nb\n</answer_2>"
    )


def test_pairwise_swaps_the_order():
    assert pairwise(fair_judge, "Rent?", "900 euros [1].", "About 900.") == ("A", True)
    assert pairwise(fair_judge, "Rent?", "About 900.", "900 euros [1].") == ("B", True)
    assert pairwise(biased_judge, "Rent?", "900 euros [1].", "About 900.") == (
        "tie",
        False,
    )
    with pytest.raises(ValueError):
        pairwise(lambda p: "Answer 1", "Q", "a", "b")


def test_position_bias():
    assert (
        position_bias([("A", True), ("tie", False), ("B", True), ("tie", False)]) == 0.5
    )
    assert position_bias([]) == 0.0
