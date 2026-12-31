from loans import Loan, parse_loan


def test_parses_a_line():
    assert parse_loan("Ada; Dune; 20") == Loan("Ada", "Dune", 20)
