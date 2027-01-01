import random

import pytest
from log_index import LogIndex
from time_limit import time_limit

LIMIT = 6


def letters(rng, length):
    return "".join(rng.choices("ab", k=length))


def slow_count(text, pattern):
    return sum(text.startswith(pattern, i) for i in range(len(text)))


def test_every_answer_matches_a_slow_model():
    rng = random.Random(1)
    for _ in range(150):
        log, model, patterns = LogIndex(), [], []
        for _ in range(60):
            action = rng.randrange(10)
            if action == 0 or not patterns:
                patterns.append(letters(rng, rng.randint(1, 3)))
                log.watch(patterns[-1])
            elif action < 5 or not model:
                model.append(letters(rng, rng.randrange(12)))
                assert log.append(model[-1]) == len(model) - 1
            elif action < 7:
                at = rng.randrange(len(model))
                model[at] = log[at] = letters(rng, rng.randrange(12))
            assert len(log) == len(model)
            pattern = rng.choice(patterns)
            start = rng.randint(0, len(model))
            stop = rng.randint(start, len(model))
            slow = [slow_count(line, pattern) for line in model]
            context = (pattern, start, stop, model)
            assert log.count(pattern, start, stop) == sum(slow[start:stop]), context
            first = next((i for i in range(start, len(model)) if slow[i]), -1)
            assert log.first_line_with(pattern, start) == first, context
            if start < stop:
                busiest = max(range(start, stop), key=slow.__getitem__)
                assert log.busiest_line(pattern, start, stop) == busiest, context
            if model:
                at = rng.randrange(len(model))
                assert log[at] == model[at]


def test_a_pattern_watched_late_counts_the_lines_already_there():
    log = LogIndex()
    for i in range(100):
        log.append("zzz" if i % 7 else "xyxyx")
    log.watch("xyx")
    assert log.count("xyx", 0, 100) == 15 * 2
    assert [log.first_line_with("xyx", start) for start in (0, 1, 99, 100)] == [0, 7, -1, -1]
    log.watch("xyx")  # again: nothing changes
    assert log.count("xyx", 0, 100) == 30
    assert log.busiest_line("xyx", 0, 100) == 0
    assert log.busiest_line("xyx", 8, 100) == 14
    assert log.busiest_line("xyx", 8, 14) == 8  # all zero: the first line of the range


def test_matches_overlap_but_never_cross_lines():
    log = LogIndex()
    log.watch("abab")
    log.watch("ab")
    for line in ("ababab", "ab", "ab"):
        log.append(line)
    assert log.count("abab", 0, 3) == 2
    assert log.count("ab", 0, 3) == 5
    log[0] = ""
    assert log.count("abab", 0, 3) == 0
    assert log.first_line_with("abab", 0) == -1
    assert log[0] == ""
    with pytest.raises(ValueError):
        log.append("ab\nab")
    with pytest.raises(ValueError):
        log[1] = "x\ny"
    assert len(log) == 3
    assert log[1] == "ab"


def test_bad_input_is_refused():
    log = LogIndex()
    log.watch("e")
    log.append("e")
    log.append("ee")
    for ask in (
        lambda: log.watch(""),
        lambda: log.count("f", 0, 1),
        lambda: log.first_line_with("f", 0),
        lambda: log.busiest_line("f", 0, 1),
        lambda: log.busiest_line("e", 1, 1),
    ):
        with pytest.raises(ValueError):
            ask()
    for ask in (
        lambda: log.count("e", 0, 3),
        lambda: log.count("e", 2, 1),
        lambda: log.count("e", -1, 1),
        lambda: log.first_line_with("e", 3),
        lambda: log.busiest_line("e", 0, 3),
        lambda: log[2],
        lambda: log[-1],
    ):
        with pytest.raises(IndexError):
            ask()
    with pytest.raises(IndexError):
        log[2] = "e"
    assert log.count("e", 0, 2) == 3
    assert log.count("e", 1, 1) == 0


# ---- scale ----


def test_range_questions_over_a_large_log():
    rng = random.Random(2)
    words = ("ERROR", "WARN", "INFO", "timeout", "user=42", "ok", "ab", "ba")
    size = 60_000
    lines = [" ".join(rng.choices(words, k=3)) for _ in range(size)]
    log = LogIndex()
    with time_limit(LIMIT):
        for pattern in ("ERROR", "timeout", "ab"):
            log.watch(pattern)
        for line in lines:
            log.append(line)
    with time_limit(LIMIT):
        for q in range(30_000):
            start, stop = rng.randrange(size // 4), size - rng.randrange(size // 4)
            assert log.count("ERROR", start, stop) > 0
            if q % 3 == 0:
                log[rng.randrange(size)] = "ERROR ab ERROR"
            assert start <= log.busiest_line("timeout", start, stop) < stop


def test_rare_matches_are_found_without_a_scan():
    size = 50_000
    rng = random.Random(3)
    log = LogIndex()
    log.watch("PANIC")
    with time_limit(LIMIT):
        for i in range(size):
            log.append(f"INFO {i}")
        log[size - 1] = "PANIC at the end"
        for _ in range(20_000):
            assert log.first_line_with("PANIC", rng.randrange(size)) == size - 1
        log[size - 1] = "calm again"
        assert log.first_line_with("PANIC", 0) == -1


def test_repetitive_lines_are_counted_with_kmp():
    log = LogIndex()
    many, almost = "a" * 500_000, "a" * 500_000 + "b"
    with time_limit(LIMIT):
        log.watch(many)
        log.watch(almost)
        log.append("a" * 1_500_000)
        assert log.count(many, 0, 1) == 1_000_001
        assert log.count(almost, 0, 1) == 0


def test_many_appends_keep_append_cheap():
    log = LogIndex()
    log.watch("x")
    log.watch("yy")
    with time_limit(LIMIT):
        for i in range(200_000):
            log.append("z" if i % 1_000 else "xyyx")
        assert log.count("x", 0, 200_000) == 400
        assert log.count("yy", 0, 200_000) == 200
        assert log.first_line_with("x", 198_001) == 199_000
