import ast
from datetime import date, timedelta
from pathlib import Path

import pytest
from library_service import LibraryService
from member_type import MemberType

DAY = date(2026, 2, 2)


def days(n: int) -> date:
    return DAY + timedelta(days=n)


@pytest.fixture
def lib() -> LibraryService:
    library = LibraryService()
    for i in range(1, 13):
        library.add_book(f"b{i}", f"Book {i}")
    library.add_member("sam", "student")
    library.add_member("pat", "staff")
    library.add_member("gus", "guest")
    return library


def test_registration_is_validated_as_before(lib):
    for action, message in [
        (lambda: lib.add_book("b1", "Again"), "book exists: b1"),
        (lambda: lib.add_book(" ", "X"), "isbn is required"),
        (lambda: lib.add_book("b99", None), "title is required"),
        (lambda: lib.add_member("al", "alien"), "unknown member type: alien"),
        (lambda: lib.add_member("sam", "guest"), "member exists: sam"),
        (lambda: lib.add_member("", "guest"), "member id is required"),
    ]:
        with pytest.raises(ValueError) as error:
            action()
        assert str(error.value) == message


def test_loan_limits_and_periods_per_type(lib):
    for i in range(1, 4):
        lib.borrow("sam", f"b{i}", DAY)
    with pytest.raises(RuntimeError, match="^loan limit reached: sam$"):
        lib.borrow("sam", "b4", DAY)
    lib.borrow("gus", "b4", DAY)
    with pytest.raises(RuntimeError, match="^loan limit reached: gus$"):
        lib.borrow("gus", "b5", DAY)
    for i in range(5, 13):
        assert lib.borrow("pat", f"b{i}", DAY) == days(28)
    with pytest.raises(RuntimeError, match="^already on loan: b1$"):
        lib.borrow("pat", "b1", DAY)
    with pytest.raises(ValueError, match="^unknown member: zed$"):
        lib.borrow("zed", "b1", DAY)
    with pytest.raises(ValueError, match="^unknown book: b77$"):
        lib.borrow("pat", "b77", DAY)


def test_fees_by_type_with_the_student_cap(lib):
    lib.borrow("sam", "b1", DAY)
    assert lib.give_back("sam", "b1", days(14 + 80)) == 500
    lib.borrow("pat", "b2", DAY)
    assert lib.give_back("pat", "b2", days(300)) == 0
    lib.borrow("gus", "b3", DAY)
    assert lib.give_back("gus", "b3", days(7)) == 0
    lib.borrow("gus", "b3", DAY)
    assert lib.give_back("gus", "b3", days(27)) == 1000
    assert lib.fines("gus") == 1000
    assert lib.outbox()[-1] == 'gus: "Book 3" was 20 days late, fee 10.00'
    with pytest.raises(RuntimeError, match="^gus has not borrowed b3$"):
        lib.give_back("gus", "b3", DAY)


def test_unpaid_fines_block_borrowing_until_paid(lib):
    lib.borrow("gus", "b1", DAY)
    lib.give_back("gus", "b1", days(18))
    assert lib.fines("gus") == 550
    with pytest.raises(RuntimeError, match="^unpaid fines: gus$"):
        lib.borrow("gus", "b2", DAY)
    with pytest.raises(ValueError, match="^payment exceeds fines: 550$"):
        lib.pay_fine("gus", 600)
    with pytest.raises(ValueError, match="^payment must be positive$"):
        lib.pay_fine("gus", 0)
    lib.pay_fine("gus", 50)
    assert lib.fines("gus") == 500
    assert lib.borrow("gus", "b2", DAY) == days(7), "exactly 5.00 owed still allows a loan"
    with pytest.raises(ValueError, match="^unknown member: nobody$"):
        lib.fines("nobody")


def test_the_overdue_report_is_sorted_by_member_then_isbn(lib):
    lib.borrow("pat", "b9", DAY)
    lib.borrow("sam", "b2", DAY)
    lib.borrow("sam", "b1", DAY)
    lib.borrow("gus", "b5", DAY)
    assert lib.overdue_report(days(30)) == (
        "Overdue on 2026-03-04:\n- gus Book 5 (23 days)\n- pat Book 9 (2 days)\n- sam Book 1 (16 days)\n- sam Book 2 (16 days)"
    )
    assert lib.overdue_report(days(7)) == "Nothing overdue"


def test_member_types_are_a_type_not_strings():
    assert [t.name for t in MemberType] == ["STUDENT", "STAFF", "GUEST"]
    assert MemberType.parse("staff") is MemberType.STAFF
    assert MemberType.STUDENT.max_loans == 3
    assert MemberType.STAFF.loan_days == 28
    assert MemberType.STUDENT.late_fee_cents(51) == 500
    assert MemberType.GUEST.late_fee_cents(7) == 350
    with pytest.raises(ValueError):
        MemberType.parse("Student ")


# ---- structure ------------------------------------------------------------------


def modules() -> list[Path]:
    return sorted(p for p in Path(".").rglob("*.py") if p.parts[0] not in ("tests", ".venv"))


def code_lines(path: Path, first: int, last: int) -> int:
    lines = path.read_text(encoding="utf-8").splitlines()[first - 1 : last]
    return sum(1 for line in lines if line.strip() and not line.strip().startswith("#"))


def test_structure_the_member_type_is_spelled_once():
    mentions = sum(
        p.read_text(encoding="utf-8").count('"student"') + p.read_text(encoding="utf-8").count("'student'")
        for p in modules()
    )
    assert mentions <= 1, f'the text "student" should appear at most once (when parsing); found {mentions}'


def test_structure_no_long_functions_and_no_primitive_obsession():
    for path in modules():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                length = code_lines(path, node.body[0].lineno, node.end_lineno or node.lineno)
                assert length <= 15, f"{path}: {node.name} has {length} lines; keep each under 16"
            if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, int):
                assert False, f"{path}:{node.lineno}: replace lists and tuples used as records with real types"
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("isinstance", "type"):
                assert False, f"{path}:{node.lineno}: no {node.func.id}()"
    service = Path("library_service.py")
    lines = code_lines(service, 1, len(service.read_text(encoding="utf-8").splitlines()))
    assert lines <= 90, f"library_service.py still has {lines} lines; move rules out of it (at most 90)"
    for node in ast.walk(ast.parse(service.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Compare):
            operands = [node.left, *node.comparators]
            assert not any(isinstance(o, ast.Constant) and isinstance(o.value, str) for o in operands), (
                f"library_service.py:{node.lineno} should not compare strings to literals"
            )
        if isinstance(node, ast.FormattedValue) and node.format_spec is not None:
            assert False, "library_service.py should not format money itself"
