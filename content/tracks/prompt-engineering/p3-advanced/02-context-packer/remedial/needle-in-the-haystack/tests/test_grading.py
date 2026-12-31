import pytest
from haystack import build, run, table, weak_depths

FILLER = ["a a a.", "b b.", "c c c c."]
NEEDLE = "The code is 42."


def test_the_two_ends():
    assert build(FILLER, NEEDLE, 9, 0.0) == "The code is 42. a a a. b b."
    assert build(FILLER, NEEDLE, 9, 1.0) == "a a a. b b. The code is 42."
    assert build(FILLER, NEEDLE, 8, 1.0) == "a a a. b The code is 42."
    assert build(FILLER, NEEDLE, 4, 0.5) == NEEDLE


def test_back_to_the_start_of_the_sentence():
    # 9 words of filler: the sentences begin at 0, 3 and 5.
    places = {0.0: 0, 0.2: 0, 0.3: 3, 0.5: 3, 0.6: 5, 0.9: 5, 1.0: 9}
    for depth, place in places.items():
        words = build(FILLER, NEEDLE, 13, depth).split()
        assert words.index("The") == place, depth


def test_the_exact_size():
    for words in range(4, 60):
        for depth in (0, 0.25, 0.5, 0.75, 1):
            text = build(FILLER, NEEDLE, words, depth)
            assert len(text.split()) == words
            assert NEEDLE in text
    with pytest.raises(ValueError):
        build(FILLER, NEEDLE, 3, 0)


def test_asking_the_model():
    prompts = []

    def model(prompt):
        prompts.append(prompt)
        text = prompt.split("\n\n")[0].split()
        if len(text) > 50:
            raise TimeoutError
        return "It is THE CODE 42" if text.index("The") < 5 else "I do not know"

    results = run(model, FILLER, NEEDLE, "What is the code?", "the code 42", [20, 60], [0.0, 1.0])
    assert results == {(20, 0.0): True, (20, 1.0): False, (60, 0.0): False, (60, 1.0): False}
    assert prompts[0] == build(FILLER, NEEDLE, 20, 0.0) + "\n\nWhat is the code?"


def test_the_table():
    results = {(120000, 1.0): False, (500, 0.25): True, (500, 1.0): True, (120000, 0.0): True}
    assert table(results).split("\n") == [
        " words  0%  25%  100%",
        "   500   ?   ok    ok",
        "120000  ok    ?     -",
    ]


def test_where_not_to_put_it():
    results = {}
    for depth, oks in {0.75: "110", 0.5: "100", 0.25: "10", 0.0: "111", 1.0: "0"}.items():
        for i, ok in enumerate(oks):
            results[i, depth] = ok == "1"
    assert weak_depths(results) == [0.5, 1.0]
    assert weak_depths({}) == []
