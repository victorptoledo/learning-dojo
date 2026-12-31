from letter import Result, parts, summarize


def test_two_parts_and_one_summary():
    text = "One two three.\n\nFour five.\n\nSix seven eight."
    assert parts(text, 5) == ["One two three.\n\nFour five.", "Six seven eight."]
    assert summarize(text, lambda prompt: prompt.split()[0], 5) == Result("One", 3, 2)
