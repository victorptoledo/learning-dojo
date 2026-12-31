from haystack import build, table


def test_in_the_middle():
    text = build(["It rains.", "We drink tea."], "The code is 42.", words=14, depth=0.5)
    assert text == "It rains. We drink tea. The code is 42. It rains. We drink tea."


def test_a_table():
    results = {(1000, 0.0): True, (1000, 0.5): True, (8000, 0.0): True, (8000, 0.5): False}
    assert table(results) == "words  0%  50%\n 1000  ok   ok\n 8000  ok    -"
