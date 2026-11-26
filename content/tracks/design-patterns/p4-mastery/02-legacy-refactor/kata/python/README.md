# Tame the God Class (Python)

`LibraryService` is the library's whole back office, grown over eight years: books, members,
loans, fines, notifications and a report in one class. It works. It also has most of the
smells in the catalogue: long methods, a member type passed around as a string and compared in
three places, lists and tuples used as records (`[title, "in"]`, `(member_id, due)`),
duplicated lookups and money formatting done inline.

Your job is the everyday job of a senior developer: make it changeable **without changing
what it does**. The visible characterisation tests pass now; keep them green after every
small step. The grading tests check much more behaviour than the visible ones, so do not
"fix" anything you find odd: keep it.

## The rules

The public API of `LibraryService` in `library_service.py` stays exactly as it is
(`add_book`, `add_member`, `borrow`, `give_back`, `pay_fine`, `fines`, `overdue_report`,
`outbox`), with the same results, the same exceptions (`ValueError` for bad arguments,
`RuntimeError` for a loan that cannot happen) and the same messages. Inside, you are free,
with these constraints:

1. **Replace the type code with a type.** Add `class MemberType(Enum)` in `member_type.py`
   with the members `STUDENT`, `STAFF`, `GUEST`, a class method `parse(text)` (the exact
   lower-case names; anything else raises `ValueError(f"unknown member type: {text}")`), and
   the rules that vary by type: the attributes `max_loans` and `loan_days` and the method
   `late_fee_cents(days_late)`. Today's rules: student 3 loans, 14 days, 10 cents a day capped
   at 500; staff 10 loans, 28 days, no fee; guest 1 loan, 7 days, 50 cents a day. The text
   `"student"` may appear at most once in all your modules.
2. **No long functions.** No function or method body in any module has more than 15
   non-blank, non-comment lines.
3. **No lists or tuples as records** (no indexing with a number such as `book[0]`) and no
   `isinstance()` or `type()`, anywhere.
4. **A smaller coordinator.** `library_service.py` has at most 90 non-blank, non-comment
   lines, compares no strings with literals and formats no money itself (no format specs in
   its f-strings).

A possible shape, not required: frozen dataclasses `Book`, `Member` and `Loan` (with
`days_late(today)`), a `format_cents(cents)` helper and a module that renders the overdue
report from the loans.

## What the grading tests check

- Registration, limits, loan periods, fees and the student cap, the fine limit (more than
  5.00 owed blocks borrowing; exactly 5.00 does not), payments and the sorted overdue report,
  with every message.
- `MemberType` as described in rule 1.
- Rules 2 to 4, by reading your modules.

> Tip: work in the order of Fowler's catalogue. *Replace Type Code with Subclasses* (here an
> enum), *Replace Conditional with Polymorphism* for the three type checks, *Replace Array
> with Object* for the lists and tuples, *Extract Function* for the long methods and *Move
> Function* for the report.
