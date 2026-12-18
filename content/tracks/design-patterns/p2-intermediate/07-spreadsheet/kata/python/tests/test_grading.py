import dataclasses
import inspect

import cell as cell_module
import pytest
from formula import Expr, parse
from ranges import Range
from report import CsvFormat, FormulasReport, MarkdownFormat, ValuesReport
from sheet import Sheet, Snapshot
from style import Style


class Tsv:
    """A format the grader invents: every report must write through it unchanged."""

    def table(self, header: list[str], rows: list[list[str]]) -> str:
        return "".join("\t".join(cells) + "\n" for cells in [header, *rows])


def sample() -> Sheet:
    sheet = Sheet()
    sheet.set("A1", "2")
    sheet.set("B1", "=A1*3")
    sheet.set("A2", "2.5")
    return sheet


def zero(name: str) -> float:
    return 0.0


def test_formulas_follow_precedence_and_parentheses():
    assert parse("1+2*3").eval(zero) == 7
    assert parse("(1+2)*3").eval(zero) == 9
    assert parse("10-4-3").eval(zero) == 3
    assert parse("8/4/2").eval(zero) == 1
    assert parse(" 2 * ( 3 + 4 ) ").eval(zero) == 14
    assert parse("2.5*2").eval(zero) == 5


def test_formulas_read_cells_and_sums():
    values = {"A1": 1.0, "B1": 2.0, "C1": 3.0, "B2": 4.0, "C2": 5.0}
    expr = parse("A1+SUM(B1:C2)*2")
    assert expr.eval(lambda name: values.get(name, 0.0)) == 29
    assert set(expr.refs()) == {"A1", "B1", "C1", "B2", "C2"}
    assert set(parse("1+2").refs()) == set()


@pytest.mark.parametrize(
    "bad",
    [
        "",
        "1+",
        "(1",
        "1)",
        "A0",
        "a1",
        "AA1",
        "A100",
        "SUM(A1)",
        "SUM(B2:A1)",
        "1 2",
        "1.",
        "2*/3",
    ],
)
def test_bad_formulas_are_rejected(bad):
    with pytest.raises(ValueError):
        parse(bad)


def test_structure_each_kind_of_expression_is_its_own_class():
    kinds = {type(parse(text)) for text in ["1", "A1", "1+2", "SUM(A1:A2)"]}
    assert len(kinds) == 4, (
        "a number, a reference, an operation and a SUM should be four classes"
    )
    assert all(issubclass(kind, Expr) for kind in kinds), (
        "each kind of expression should subclass formula.Expr"
    )
    assert inspect.isabstract(Expr), "Expr should be an abstract base class"


def test_ranges_walk_row_by_row():
    assert list(Range.parse("A1:C2")) == ["A1", "B1", "C1", "A2", "B2", "C2"]
    assert list(Range.parse("B3:B3")) == ["B3"]
    assert len(list(Range.parse("A1:Z99"))) == 26 * 99
    cells = Range.parse("A1:B1")
    first, second = iter(cells), iter(cells)
    assert next(first) == "A1"
    assert next(first) == "B1"
    with pytest.raises(StopIteration):
        next(first)
    assert next(second) == "A1", "each iteration walks the range on its own"


@pytest.mark.parametrize(
    "bad", ["C2:A1", "A2:A1", "A1", "A1:", "a1:b2", "A0:B1", "A1:B100"]
)
def test_bad_ranges_are_rejected(bad):
    with pytest.raises(ValueError):
        Range.parse(bad)


def test_structure_a_range_computes_its_cells_as_it_goes():
    assert inspect.isgeneratorfunction(Range.__iter__), (
        "Range.__iter__ should be a generator (use yield)"
    )
    cells = Range.parse("A1:Z99")
    stored = getattr(cells, "__dict__", {}) | {
        s: getattr(cells, s) for s in getattr(type(cells), "__slots__", ())
    }
    assert not any(isinstance(v, (list, tuple, set, dict)) for v in stored.values()), (
        "Range should not store the list of its cells"
    )


def test_formulas_follow_their_inputs():
    sheet = Sheet()
    sheet.set("A1", "2")
    sheet.set("B1", "=A1*3")
    assert sheet.value("B1") == 6
    sheet.set("A1", "5")
    assert sheet.value("B1") == 15
    sheet.set("C1", "=B1+A1")
    assert sheet.value("C1") == 20
    sheet.set("A2", "-3.5")
    assert sheet.value("A2") == -3.5
    assert sheet.input("B1") == "=A1*3"
    assert sheet.value("Z9") == 0
    assert sheet.input("Z9") == ""


def test_set_returns_the_changed_cells_in_dependency_order():
    sheet = Sheet()
    sheet.set("A1", "1")
    sheet.set("B1", "=A1+1")
    sheet.set("C1", "=A1*2")
    sheet.set("D1", "=B1+C1")
    sheet.set("E1", "=A1*0")
    changed = sheet.set("A1", "2")
    assert set(changed) == {"A1", "B1", "C1", "D1"}, "E1 stays 0, so it did not change"
    assert len(changed) == 4
    assert changed[0] == "A1"
    assert changed[-1] == "D1"
    assert sheet.value("D1") == 7
    assert sheet.set("A1", "2") == []
    assert sheet.set("F1", "=1+1") == ["F1"]


def test_clearing_a_cell_updates_its_dependents():
    sheet = Sheet()
    sheet.set("A1", "4")
    sheet.set("B1", "=A1+1")
    assert sheet.set("A1", "") == ["A1", "B1"]
    assert sheet.value("B1") == 1
    assert sheet.input("A1") == ""


def test_cycles_are_refused_and_change_nothing():
    sheet = Sheet()
    sheet.set("A1", "1")
    sheet.set("B1", "=A1+1")
    with pytest.raises(ValueError):
        sheet.set("A1", "=B1")
    assert sheet.input("A1") == "1"
    assert sheet.value("B1") == 2
    with pytest.raises(ValueError):
        sheet.set("C1", "=C1")
    assert sheet.input("C1") == ""
    with pytest.raises(ValueError):
        sheet.set("D1", "=SUM(A1:E1)")
    assert sheet.set("D1", "=SUM(A1:C1)") == ["D1"]
    assert sheet.value("D1") == 3


def test_bad_inputs_are_rejected():
    sheet = Sheet()
    sheet.set("A1", "1")
    for name, text in [("A1", "abc"), ("A1", "=1+"), ("a1", "1"), ("A1", "1e3")]:
        with pytest.raises(ValueError):
            sheet.set(name, text)
    assert sheet.input("A1") == "1"


def test_structure_cells_do_not_know_each_other():
    sheet = sample()
    found = []
    for value in vars(sheet).values():
        if isinstance(value, dict):
            found += [v for v in value.values() if isinstance(v, cell_module.Cell)]
    assert found, "the Sheet should keep its cells as cell.Cell objects in a dict"
    for each in found:
        attributes = getattr(each, "__dict__", {}) | {
            s: getattr(each, s) for s in getattr(type(each), "__slots__", ())
        }
        for key, value in attributes.items():
            assert not isinstance(
                value, (cell_module.Cell, Sheet, list, tuple, set, dict)
            ), (
                f"a Cell talks to other cells only through the Sheet, so it should not hold them: {key}"
            )


def test_snapshots_restore_values_inputs_and_styles():
    sheet = sample()
    sheet.style("A1", True, "red")
    red = sheet.style_of("A1")
    snapshot = sheet.save()
    sheet.set("A1", "10")
    sheet.set("C1", "=B1")
    sheet.style("A1", False, "blue")
    assert sheet.value("C1") == 30
    sheet.restore(snapshot)
    assert sheet.value("B1") == 6
    assert sheet.input("A1") == "2"
    assert sheet.input("C1") == ""
    assert sheet.value("C1") == 0
    assert sheet.style_of("A1") is red
    sheet.set("A1", "4")
    assert sheet.value("B1") == 12, (
        "after a restore the formulas still follow their inputs"
    )
    sheet.restore(snapshot)
    assert sheet.value("B1") == 6, "a snapshot does not change after it is taken"


def test_structure_a_snapshot_is_opaque():
    assert Snapshot is not Sheet
    public = [name for name in dir(sample().save()) if not name.startswith("_")]
    assert public == [], f"only the Sheet may read a Snapshot: {public}"


def test_styles_are_shared_between_cells_that_look_the_same():
    sheet = Sheet()
    assert sheet.distinct_styles() == 1
    assert sheet.style_of("A1") is sheet.style_of("B2")
    assert sheet.style_of("A1") == Style(False, "black")
    for name in Range.parse("A1:Z99"):
        sheet.style(name, int(name[1:]) % 2 == 0, "red")
    assert sheet.distinct_styles() == 3
    assert sheet.style_of("A2") is sheet.style_of("Z98")
    assert sheet.style_of("A1") is sheet.style_of("Q37")
    assert sheet.style_of("A1") != sheet.style_of("A2")
    assert sheet.style_of("A1").color == "red"
    assert not sheet.style_of("A1").bold


def test_structure_a_style_cannot_change():
    style = Sheet().style_of("A1")
    assert dataclasses.is_dataclass(Style) and Style.__dataclass_params__.frozen, (
        "Style is shared, so it should be a frozen dataclass"
    )
    with pytest.raises(dataclasses.FrozenInstanceError):
        style.color = "red"  # type: ignore[misc]


def test_reports_in_csv_and_markdown():
    sheet = sample()
    cells = Range.parse("A1:B2")
    assert ValuesReport(CsvFormat()).render(sheet, cells) == "#,A,B\n1,2,6\n2,2.5,0\n"
    assert (
        ValuesReport(MarkdownFormat()).render(sheet, cells)
        == "| # | A | B |\n| --- | --- | --- |\n| 1 | 2 | 6 |\n| 2 | 2.5 | 0 |\n"
    )
    assert (
        FormulasReport(CsvFormat()).render(sheet, cells) == "#,A,B\n1,2,=A1*3\n2,2.5,\n"
    )
    assert (
        ValuesReport(CsvFormat()).render(sheet, Range.parse("B1:C1"))
        == "#,B,C\n1,6,0\n"
    )


def test_formats_escape_what_needs_it():
    assert (
        CsvFormat().table(["a", "b,c"], [['x"y', "z"], ["1\n2", ""]])
        == 'a,"b,c"\n"x""y",z\n"1\n2",\n'
    )
    assert MarkdownFormat().table(["a|b"], [["c"]]) == "| a\\|b |\n| --- |\n| c |\n"


def test_a_new_format_works_with_every_report():
    sheet = sample()
    cells = Range.parse("A1:B1")
    assert ValuesReport(Tsv()).render(sheet, cells) == "#\tA\tB\n1\t2\t6\n"
    assert FormulasReport(Tsv()).render(sheet, cells) == "#\tA\tB\n1\t2\t=A1*3\n"


def test_structure_reports_hold_a_format():
    shared = set(ValuesReport.__mro__[1:]) & set(FormulasReport.__mro__[1:]) - {object}
    assert shared, "ValuesReport and FormulasReport should share a Report base class"
    tsv = Tsv()
    report = ValuesReport(tsv)
    assert tsv in vars(report).values(), (
        "the report should keep the Format it writes through"
    )
    own = {name for name, member in vars(ValuesReport).items() if callable(member)} | {
        name for name, member in vars(FormulasReport).items() if callable(member)
    }
    assert "render" not in own, (
        "render belongs to the shared Report; each report only says what a cell shows"
    )
