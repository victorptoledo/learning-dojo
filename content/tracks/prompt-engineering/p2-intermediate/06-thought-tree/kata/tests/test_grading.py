import pytest

from tot import Node, SearchResult, beam_search, parse_proposals, parse_score

# ---- parse_proposals --------------------------------------------------------------------


@pytest.mark.parametrize(
    "text",
    [
        "1. add 4 and 9\n2. multiply 10 by 13",
        "1) add 4 and 9\n2) multiply 10 by 13",
        "- add 4 and 9\n* multiply 10 by 13",
        "Step 1: add 4 and 9\nstep 2: multiply 10 by 13",
        "\n  add 4 and 9  \n\n   multiply 10 by 13\n",
    ],
)
def test_proposals_drop_list_markers_and_blank_lines(text):
    assert parse_proposals(text, 5) == ["add 4 and 9", "multiply 10 by 13"]


def test_proposals_keep_the_first_of_duplicates_and_stop_at_the_limit():
    text = "1. a\n2. b\n3. a\n4. c\n5. d"
    assert parse_proposals(text, 3) == ["a", "b", "c"]
    assert parse_proposals(text, 1) == ["a"]


def test_proposals_keep_numbers_inside_a_thought():
    assert parse_proposals("1. 13 - 9 = 4\n2. 10 * 4 = 40", 5) == [
        "13 - 9 = 4",
        "10 * 4 = 40",
    ]


def test_no_proposals():
    assert parse_proposals("", 3) == []
    assert parse_proposals("1.\n-\n", 3) == []


# ---- parse_score ------------------------------------------------------------------------


@pytest.mark.parametrize(
    "text,score",
    [
        ("sure", 1.0),
        ("Likely.", 0.5),
        ("IMPOSSIBLE", 0.0),
        ("The numbers left are 4 and 6, so: sure", 1.0),
        ("At first this looks likely, but 4 * 7 is too big: impossible", 0.0),
        ("Score: 7/10", 0.7),
        ("I would give it 8.5 / 10", 0.85),
        ("15/10, amazing", 1.0),
        ("sure... on reflection 3/10", 0.3),
        ("I am unsure", 0.0),
        ("no idea", 0.0),
    ],
)
def test_scores(text, score):
    assert parse_score(text) == pytest.approx(score)


# ---- beam_search ------------------------------------------------------------------------

PROPOSALS = {
    (): "1. a\n2. b\n3. c\n4. d",
    ("a",): "a1",
    ("b",): "- b1\n- b2",
    ("c",): "c1",
    ("a", "a1"): "a1x",
    ("b", "b1"): "b1x",
}
JUDGEMENTS = {
    ("a",): "likely",
    ("b",): "sure",
    ("c",): "impossible",
    ("d",): "7/10",
    ("a", "a1"): "sure",
    ("b", "b1"): "3/10",
    ("b", "b2"): "impossible",
    ("c", "c1"): "sure",
    ("a", "a1", "a1x"): "2/10",
    ("b", "b1", "b1x"): "4/10",
}


class Model:
    def __init__(self):
        self.proposed: list[tuple] = []
        self.judged: list[tuple] = []

    def propose(self, path):
        self.proposed.append(path)
        return PROPOSALS.get(path, "")

    def judge(self, path):
        self.judged.append(path)
        return JUDGEMENTS[path]


def search(model=None, **options):
    model = model or Model()
    settings = {"depth": 2, "beam_width": 2, "branching": 3, "threshold": 0.1} | options
    return beam_search(model.propose, model.judge, **settings)


def test_keeps_the_best_of_each_level():
    assert search() == SearchResult(Node(("a", "a1"), 1.0), 9, False)


def test_proposes_for_each_kept_path_and_judges_each_new_one():
    model = Model()
    search(model)
    assert model.proposed == [(), ("b",), ("a",)]
    assert model.judged == [
        ("a",),
        ("b",),
        ("c",),
        ("b", "b1"),
        ("b", "b2"),
        ("a", "a1"),
    ]


def test_branching_limits_the_proposals_used():
    model = Model()
    result = search(model, branching=4, depth=1)
    assert ("d",) in model.judged and result == SearchResult(
        Node(("b",), 1.0), 5, False
    )


def test_beam_width_one_follows_a_single_path():
    assert search(beam_width=1) == SearchResult(Node(("b",), 1.0), 7, False)


def test_without_a_threshold_nothing_is_pruned():
    model = Model()
    result = search(model, threshold=0.0, beam_width=3)
    assert model.proposed == [(), ("b",), ("a",), ("c",)]
    assert result == SearchResult(Node(("a", "a1"), 1.0), 11, False)


def test_a_goal_ends_the_search_at_once():
    model = Model()
    result = search(model, depth=5, is_goal=lambda path: path[-1] == "b1")
    assert result == SearchResult(Node(("b", "b1"), 0.3), 9, True)
    assert model.proposed == [(), ("b",), ("a",)]


def test_a_goal_on_the_first_level():
    assert search(is_goal=lambda path: path == ("a",)) == SearchResult(
        Node(("a",), 0.5), 4, True
    )


def test_the_best_goal_wins_when_several_are_reached():
    result = search(is_goal=lambda path: len(path) == 2)
    assert result == SearchResult(Node(("a", "a1"), 1.0), 9, True)


def test_deeper_levels_keep_the_best_so_far():
    assert search(depth=3) == SearchResult(Node(("a", "a1"), 1.0), 13, False)


def test_the_search_stops_when_nothing_survives():
    model = Model()
    result = search(model, depth=6, threshold=0.6, beam_width=1)
    assert result == SearchResult(Node(("b",), 1.0), 7, False)
    assert model.proposed == [(), ("b",)]


def test_no_proposals_at_all():
    def propose(path):
        return ""

    def judge(path):
        raise AssertionError("nothing to judge")

    result = beam_search(propose, judge, depth=3, beam_width=2, branching=2)
    assert result == SearchResult(None, 1, False)


@pytest.mark.parametrize("option", ["depth", "beam_width", "branching"])
def test_settings_must_be_at_least_one(option):
    with pytest.raises(ValueError):
        search(**{option: 0})
