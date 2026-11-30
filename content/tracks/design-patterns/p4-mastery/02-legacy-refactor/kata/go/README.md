# Tame the God Class (Go)

`LibraryService` is the library's whole back office, grown over eight years: books, members,
loans, fines, notifications and a report in one type. It works. It also has most of the
smells in the catalogue: long methods, a member type passed around as a string and compared in
three places, arrays and `[]any` used as records (`[2]string{title, "in"}`, `[]any{memberID,
due}`) with type assertions to read them back, duplicated lookups and money formatting done
inline.

Your job is the everyday job of a senior developer: make it changeable **without changing
what it does**. The visible characterisation tests pass now; keep them green after every
small step. The grading tests check much more behaviour than the visible ones, so do not
"fix" anything you find odd: keep it.

## The rules

The public API of package `library` stays exactly as it is (`NewLibraryService`, `AddBook`,
`AddMember`, `Borrow`, `GiveBack`, `PayFine`, `Fines`, `OverdueReport`, `Outbox`), with the
same results and the same error messages. Inside, you are free, with these constraints:

1. **Replace the type code with a type.** Add `type MemberType int` with the constants
   `Student`, `Staff` and `Guest` (in that order), `MemberTypes()` listing them,
   `ParseMemberType(text) (MemberType, error)` (the exact lower-case names; anything else is
   the error `unknown member type: <text>`), and the rules that vary by type as methods:
   `MaxLoans() int`, `LoanDays() int`, `LateFeeCents(daysLate int64) int64`. Today's rules:
   student 3 loans, 14 days, 10 cents a day capped at 500; staff 10 loans, 28 days, no fee;
   guest 1 loan, 7 days, 50 cents a day. The text `"student"` may appear at most once in all
   your files (a table of rules indexed by the type is a good home for it).
2. **No long functions.** No function or function-literal body in any file has more than 15
   lines of code (blank lines and comments do not count).
3. **No arrays or `any` as records**: no fixed-size array types, no `any` or `interface{}`
   and no type assertions, anywhere.
4. **A smaller coordinator.** `library.go` has at most 140 lines of code, compares no strings
   with literals (no `== "..."` and no `case "...":`) and formats no money itself (no
   `%02d`).

A possible shape, not required: structs `Book`, `Member` and `Loan` (with a `DaysLate(today)`
method), a `FormatCents(cents)` helper and a function in its own file that renders the overdue
report from the loans.

## What the grading tests check

- Registration, limits, loan periods, fees and the student cap, the fine limit (more than
  5.00 owed blocks borrowing; exactly 5.00 does not), payments and the sorted overdue report,
  with every message.
- `MemberType` as described in rule 1.
- Rules 2 to 4, read from your code with `go/ast`.
- `go vet` and `gofmt` are happy.

> Tip: work in the order of Fowler's catalogue. *Replace Type Code with Subclasses* (here a
> named integer type with methods), *Replace Conditional with Polymorphism* for the three type
> checks, *Replace Array with Object* for the arrays, *Extract Function* for the long methods
> and *Move Function* for the report.
