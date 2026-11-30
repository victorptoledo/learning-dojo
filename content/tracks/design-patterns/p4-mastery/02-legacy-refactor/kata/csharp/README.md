# Tame the God Class (C#)

`LibraryService` is the library's whole back office, grown over eight years: books, members,
loans, fines, notifications and a report in one class. It works. It also has most of the
smells in the catalogue: long methods, a member type passed around as a string and compared in
three places, arrays used as records (`string[] {title, "in"}`, `object[] {memberId, due}`)
with casts to read them back, duplicated lookups and money formatting done inline.

Your job is the everyday job of a senior developer: make it changeable **without changing
what it does**. The visible characterisation tests pass now; keep them green after every
small step. The grading tests check much more behaviour than the visible ones, so do not
"fix" anything you find odd: keep it.

## The rules

The public API of `LibraryService` stays exactly as it is (`AddBook`, `AddMember`, `Borrow`,
`GiveBack`, `PayFine`, `Fines`, `OverdueReport`, `Outbox`), with the same results, the same
exceptions (`ArgumentException`, `InvalidOperationException`) and the same messages. Inside,
you are free, with these constraints:

1. **Replace the type code with a type.** A C# `enum` cannot carry behaviour, so add
   `sealed class MemberType` with one static instance per type (`Student`, `Staff`, `Guest`),
   `static IReadOnlyList<MemberType> Values` in that order, `static MemberType Parse(string
   text)` (the exact lower-case names; anything else throws `ArgumentException("unknown member
   type: " + text)`), and the rules that vary by type: `string Name` (`"Student"`, ...), `int
   MaxLoans`, `int LoanDays`, `long LateFeeCents(long daysLate)`. Today's rules: student 3
   loans, 14 days, 10 cents a day capped at 500; staff 10 loans, 28 days, no fee; guest 1
   loan, 7 days, 50 cents a day. The text `"student"` may appear at most once in all your
   sources.
2. **No long methods.** No method, constructor or lambda body in any file has more than 15
   non-blank lines (lines holding only a brace do not count).
3. **No arrays as records** (`object[]`, `string[]`) and no casts such as `(string)` or
   `(DateOnly)`, anywhere.
4. **A smaller coordinator.** `LibraryService.cs` has at most 110 non-blank lines (comments
   and brace-only lines do not count), compares no strings with literals and formats no money
   itself (no `:D2`, no `string.Format`).

A possible shape, not required: records `Book`, `Member` and `Loan` (with `DaysLate(today)`),
a `Money.Format(cents)` helper and an `OverdueReport` that renders the report from the loans.

## What the grading tests check

- Registration, limits, loan periods, fees and the student cap, the fine limit (more than
  5.00 owed blocks borrowing; exactly 5.00 does not), payments and the sorted overdue report,
  with every message.
- `MemberType` as described in rule 1.
- Rules 2 to 4, by reading your sources.

> Tip: work in the order of Fowler's catalogue. *Replace Type Code with Subclasses* (here a
> class with one instance per type), *Replace Conditional with Polymorphism* for the three type
> checks, *Replace Array with Object* for the arrays, *Extract Function* for the long methods
> and *Move Function* for the report.
