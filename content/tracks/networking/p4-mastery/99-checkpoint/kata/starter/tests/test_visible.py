from campus import WEB, campus

from change import Path, problems, review, trace


def test_the_campus_is_sound():
    assert problems(campus()) == []


def test_the_main_path():
    assert trace(campus(), WEB) == Path("delivered", ["office", "core1", "dc"])


def test_no_change_is_approved():
    assert review(campus(), campus(), [WEB]).verdict == "approve"
