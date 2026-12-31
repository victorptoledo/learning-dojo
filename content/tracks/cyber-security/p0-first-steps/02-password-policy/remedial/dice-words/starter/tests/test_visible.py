from passphrase import bits, make

WORDS = ["lamp", "river", "cactus", "moon"]


def test_three_words():
    assert make(WORDS, 3, pick=lambda words: words[1]) == "river river river"
    assert bits(WORDS, 3) == 6
