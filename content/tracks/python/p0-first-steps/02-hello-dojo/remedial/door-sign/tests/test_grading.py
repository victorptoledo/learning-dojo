import pytest
from sign import door_sign, main


def test_spaces_around_the_room_are_removed():
    assert door_sign("  Lab 2 ") == "Lab 2: come in"


def test_a_busy_room():
    assert door_sign("Library", busy=True) == "Library: do not disturb"


def test_a_blank_room_has_a_fallback_name():
    assert door_sign("") == "Room: come in"
    assert door_sign("   ", busy=True) == "Room: do not disturb"


def test_busy_is_keyword_only():
    with pytest.raises(TypeError):
        door_sign("Library", True)


def test_main_prints_one_sign_per_room(capsys):
    assert main(["Library", "Lab"]) == 0
    assert capsys.readouterr().out == "Library: come in\nLab: come in\n"


@pytest.mark.parametrize("argv", [["--busy", "Library", "Lab"], ["Library", "--busy", "Lab"]])
def test_main_accepts_busy_anywhere(argv, capsys):
    assert main(argv) == 0
    assert capsys.readouterr().out == "Library: do not disturb\nLab: do not disturb\n"


@pytest.mark.parametrize("argv", [[], ["--busy"]])
def test_main_without_rooms_prints_nothing(argv, capsys):
    assert main(argv) == 1
    assert capsys.readouterr().out == ""
