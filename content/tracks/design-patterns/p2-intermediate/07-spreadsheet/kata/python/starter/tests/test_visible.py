from formula import parse
from ranges import Range
from sheet import Sheet


def test_formulas_follow_precedence():
    assert parse("1+2*3").eval(lambda name: 0.0) == 7
    assert parse("(1+2)*3").eval(lambda name: 0.0) == 9


def test_ranges_walk_row_by_row():
    assert list(Range.parse("A1:B2")) == ["A1", "B1", "A2", "B2"]


def test_formulas_follow_their_inputs():
    sheet = Sheet()
    sheet.set("A1", "2")
    sheet.set("B1", "=A1*3")
    sheet.set("A1", "5")
    assert sheet.value("B1") == 15
