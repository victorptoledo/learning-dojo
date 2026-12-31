import pytest
from log_index import LogIndex


def test_the_example_of_the_readme():
    log = LogIndex()
    log.watch("ERROR")
    log.append("09:00 INFO start")
    log.append("09:01 ERROR disk ERROR retry")
    log.append("09:02 INFO ok")
    log.append("09:03 ERROR net")
    log.watch("aa")
    assert log.append("aaaa") == 4
    assert log.count("ERROR", 0, 5) == 3
    assert log.count("aa", 0, 5) == 3
    assert log.first_line_with("ERROR", 0) == 1
    assert log.first_line_with("ERROR", 2) == 3
    assert log.busiest_line("ERROR", 0, 5) == 1
    log[1] = "09:01 INFO fixed"
    assert log.count("ERROR", 0, 5) == 1
    assert log.busiest_line("ERROR", 0, 5) == 3
    assert log.first_line_with("ERROR", 4) == -1


def test_questions_need_a_watched_pattern():
    log = LogIndex()
    log.append("x")
    with pytest.raises(ValueError):
        log.count("x", 0, 1)
