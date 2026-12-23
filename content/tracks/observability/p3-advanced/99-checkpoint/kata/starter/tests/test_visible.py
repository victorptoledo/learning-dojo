from pipeline import aggregate


def test_dropping_a_label_adds_up_the_counters():
    before = [
        {"name": "hits_total", "labels": {"user": "ana"}, "value": 2},
        {"name": "hits_total", "labels": {"user": "bo"}, "value": 3},
    ]
    assert aggregate(before, "hits_total", ["user"]) == [
        {"name": "hits_total", "labels": {}, "value": 5}
    ]
