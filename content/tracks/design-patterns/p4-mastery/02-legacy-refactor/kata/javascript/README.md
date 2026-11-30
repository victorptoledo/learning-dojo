# Tame the God Class (TypeScript)

`LibraryService` is the library's whole back office, grown over eight years: books, members,
loans, fines, notifications and a report in one class. It works. It also has most of the
smells in the catalogue: long methods, a member type passed around as a string and compared in
three places, tuples used as records (`[title, "in"]`, `[memberId, due]`), duplicated lookups
and money formatting done inline.

Your job is the everyday job of a senior developer: make it changeable **without changing
what it does**. The visible characterisation tests pass now; keep them green after every
small step. The grading tests check much more behaviour than the visible ones, so do not
"fix" anything you find odd: keep it.

Days are ISO strings such as `"2026-01-05"`; `dates.ts` (`addDays`, `daysBetween`) is a helper
the back office already had: keep using it.

## The rules

The public API of `LibraryService` in `libraryService.ts` stays exactly as it is (`addBook`,
`addMember`, `borrow`, `giveBack`, `payFine`, `fines`, `overdueReport`, `outbox`), with the
same results, the same errors (`RangeError` for bad arguments, `Error` for a loan that cannot
happen) and the same messages. Inside, you are free, with these constraints:

1. **Replace the type code with a type.** The dojo compiles with `erasableSyntaxOnly`, so
   there is no `enum`: add `class MemberType` in `memberType.ts` with one static instance per
   type (`STUDENT`, `STAFF`, `GUEST`), `static values()` in that order, `static parse(text)`
   (the exact lower-case names; anything else throws `RangeError("unknown member type: " +
   text)`), and the rules that vary by type: the read-only properties `name`, `maxLoans` and
   `loanDays` and the method `lateFeeCents(daysLate)`. Today's rules: student 3 loans, 14
   days, 10 cents a day capped at 500; staff 10 loans, 28 days, no fee; guest 1 loan, 7 days,
   50 cents a day. The text `"student"` may appear at most once in all your sources.
2. **No long functions.** No function, method or arrow-function body in any file has more
   than 15 non-blank lines.
3. **No tuples as records** (no indexing with a number such as `book[0]`) and no
   `instanceof`, anywhere.
4. **A smaller coordinator.** `libraryService.ts` has at most 110 non-blank lines (comments
   count as blank), compares no strings with literals and formats no money itself (no
   `padStart` or `toFixed`).

A possible shape, not required: `Book` and `Member` interfaces, a `Loan` class with
`daysLate(today)`, a `formatCents(cents)` helper and a module that renders the overdue report
from the loans.

## What the grading tests check

- Registration, limits, loan periods, fees and the student cap, the fine limit (more than
  5.00 owed blocks borrowing; exactly 5.00 does not), payments and the sorted overdue report,
  with every message.
- `MemberType` as described in rule 1.
- Rules 2 to 4, by reading your sources.

> Tip: work in the order of Fowler's catalogue. *Replace Type Code with Subclasses* (here a
> class with one instance per type), *Replace Conditional with Polymorphism* for the three type
> checks, *Replace Array with Object* for the tuples, *Extract Function* for the long methods
> and *Move Function* for the report.
