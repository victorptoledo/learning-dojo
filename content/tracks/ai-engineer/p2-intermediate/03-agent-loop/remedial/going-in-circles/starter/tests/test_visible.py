from watch import Verdict, Watch


def test_the_same_search_three_times():
    watch = Watch(repeats=3)
    for _ in range(2):
        assert watch.before("search", {"q": "cats"}) == Verdict("run")
        watch.after("nothing found")
    verdict = watch.before("search", {"q": "cats"})
    assert verdict.action == "warn"
    assert verdict.reason.startswith("you have called search 2 times")
