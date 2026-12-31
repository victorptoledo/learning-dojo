from watch import Verdict, Watch


def play(watch, calls):
    """'a1=x' calls the tool a with the argument 1 and gets the result x. Returns the first letters of the verdicts."""
    seen = ""
    for call in calls.split():
        tool, _, result = call.partition("=")
        verdict = watch.before(tool[0], {"n": tool[1:]})
        seen += verdict.action[0]
        if verdict.action == "run":
            watch.after(result)
    return seen


REPEATED = "you have called {} {} times with these arguments and got the same result: try something else"


def test_all_different():
    assert play(Watch(), "a1=x a2=x a3=x b1=x b2=x b3=x a4=x") == "r" * 7


def test_same_result_every_time():
    watch = Watch(repeats=3)
    assert play(watch, "a1=x b1=y a1=x b2=y") == "rrrr"
    assert watch.before("a", {"n": "1"}) == Verdict("warn", REPEATED.format("a", 2))
    assert play(Watch(repeats=2), "a1=x a1=x") == "rw"


def test_a_new_result_starts_again():
    assert play(Watch(repeats=3), "a1=x a1=x2 a1=x3 a1=x4 a1=x5") == "rrrrr"
    assert play(Watch(repeats=3), "a1=x a1=y a1=y a1=y") == "rrrw"
    assert play(Watch(repeats=3), "a1=x a1=y a1=x a1=x a1=x") == "rrrrw"


def test_which_arguments_are_equal():
    watch = Watch(repeats=2)
    for arguments in [{"a": 1, "b": {"c": 1, "d": [1]}}, {"a": "1"}, {"a": 1}, {"a": True}, {}]:
        assert watch.before("t", arguments).action == "run"
        watch.after("x")
    assert watch.before("t", {"b": {"d": [1], "c": 1}, "a": 1}).action == "warn"
    assert watch.before("u", {"a": 1}).action == "run"


def test_back_and_forth():
    watch = Watch(repeats=9)
    assert play(watch, "w1=1 r1=2 w1=3 r1=4") == "rrrr"
    assert watch.before("w", {"n": "1"}) == Verdict("warn", "you are going back and forth between r and w")
    assert watch.before("r", {"n": "1"}) == Verdict("warn", "you are going back and forth between r and w")
    assert watch.before("w", {"n": "1"}) == Verdict("stop", "three warnings")
    same_name = Watch(repeats=9)
    play(same_name, "r1=1 r2=2 r1=3 r2=4")
    assert same_name.before("r", {"n": "1"}).reason == "you are going back and forth between r and r"


def test_nearly_back_and_forth():
    assert play(Watch(repeats=9), "a1=1 b1=2 a1=3 b1=4 c1=5 a1=6 b1=7 a1=8") == "r" * 8
    assert play(Watch(repeats=9), "a1=1 a1=2 a1=3 a1=4 a1=5 a1=6") == "r" * 6
    assert play(Watch(repeats=9), "b1=2 a1=3 b1=4 a2=1") == "rrrr"


def test_three_warnings_of_any_kind():
    watch = Watch(repeats=2, budget=50)
    assert play(watch, "a1=x a1 b1=y b1 c1=z d1=z d1") == "rwrwrrs"


def test_the_budget_counts_only_what_ran():
    watch = Watch(repeats=2, budget=3)
    assert play(watch, "a1=x a1 a2=x a3=x") == "rwrr"
    assert watch.before("a", {"n": "4"}) == Verdict("stop", "budget of 3 calls is used up")
    assert watch.before("a", {"n": "1"}).reason == "budget of 3 calls is used up"
