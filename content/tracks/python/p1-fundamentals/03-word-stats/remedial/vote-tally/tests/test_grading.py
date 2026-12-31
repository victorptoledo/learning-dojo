from votes import by_initial, clean, ranking

VOTES = [" Ada", "grace", "ADA", "", "Alan ", "Grace", "ada"]


def test_clean_keeps_the_order_and_the_repeats():
    assert clean(VOTES) == ["ada", "grace", "ada", "alan", "grace", "ada"]


def test_clean_drops_votes_that_are_only_spaces():
    assert clean(["  ", "\t", "Bob"]) == ["bob"]


def test_clean_folds_case_for_every_alphabet():
    assert clean(["GROß", "gross"]) == ["gross", "gross"]


def test_clean_does_not_change_its_input():
    votes = [" Ada", ""]
    clean(votes)
    assert votes == [" Ada", ""]


def test_ranking_counts_every_spelling_together():
    assert ranking(VOTES) == [("ada", 3), ("grace", 2), ("alan", 1)]


def test_ranking_breaks_ties_alphabetically():
    assert ranking(["zoe", "bob", "ana", "zoe", "bob"]) == [("bob", 2), ("zoe", 2), ("ana", 1)]


def test_by_initial_lists_each_name_once():
    assert by_initial(VOTES) == {"a": ["ada", "alan"], "g": ["grace"]}


def test_by_initial_keys_are_sorted():
    assert list(by_initial(["zoe", "ana", "mia"])) == ["a", "m", "z"]


def test_no_votes():
    assert clean([]) == []
    assert ranking(["", " "]) == []
    assert by_initial([]) == {}


def test_votes_can_be_a_generator():
    assert ranking(vote for vote in VOTES) == [("ada", 3), ("grace", 2), ("alan", 1)]
