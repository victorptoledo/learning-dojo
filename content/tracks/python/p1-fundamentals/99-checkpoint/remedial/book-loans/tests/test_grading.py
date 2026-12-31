import pytest
from loans import Loan, late, parse_loan, read_loans, titles_by_member

LOANS = [
    Loan("Grace", "Emma", 15),
    Loan("Ada", "Dune", 20),
    Loan("Ada", "Circe", 3),
    Loan("Alan", "Beloved", 20),
]


def test_spaces_around_the_fields_are_removed():
    assert parse_loan("  Ada ;Dune;  0\n") == Loan("Ada", "Dune", 0)


@pytest.mark.parametrize(
    "line",
    ["Ada; Dune", "Ada; Dune; 3; 4", " ; Dune; 3", "Ada; ; 3", "Ada; Dune; soon", "Ada; Dune; -1", "Ada; Dune;"],
)
def test_malformed_lines_raise_value_error(line):
    with pytest.raises(ValueError):
        parse_loan(line)


def test_read_loans_keeps_the_good_lines_and_numbers_the_bad_ones():
    lines = ["Ada; Dune; 20", "", "Alan; Emma", "Ada; Circe; 3", "x; y; z"]
    assert read_loans(lines) == ([Loan("Ada", "Dune", 20), Loan("Ada", "Circe", 3)], [3, 5])


def test_read_loans_accepts_any_iterable():
    assert read_loans(line for line in ["Ada; Dune; 1"]) == ([Loan("Ada", "Dune", 1)], [])
    assert read_loans([]) == ([], [])


def test_titles_by_member_sorts_titles_and_members():
    report = titles_by_member(LOANS)
    assert report == {"Ada": ["Circe", "Dune"], "Alan": ["Beloved"], "Grace": ["Emma"]}
    assert list(report) == ["Ada", "Alan", "Grace"]


def test_a_member_can_have_two_copies():
    assert titles_by_member([Loan("Ada", "Dune", 1), Loan("Ada", "Dune", 2)]) == {"Ada": ["Dune", "Dune"]}


def test_late_puts_the_latest_first_and_breaks_ties_by_title():
    assert late(LOANS) == [("Beloved", 6), ("Dune", 6), ("Emma", 1)]


def test_a_loan_at_the_limit_is_not_late():
    assert late([Loan("Ada", "Dune", 14)]) == []
    assert late([Loan("Ada", "Dune", 14)], limit=13) == [("Dune", 1)]


def test_the_limit_is_keyword_only():
    with pytest.raises(TypeError):
        late(LOANS, 10)
