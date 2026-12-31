# Library Loans (TypeScript)

`library/` lends books. Its folders look right (`domain`, `application`, `adapters`), but the
arrows do not: the loan policy reads a global `inMemoryLoans`, the use cases reach for their
adapters and the console, and everything asks `new Date()`, so no test can say "it is the 1st
of March". You will **write the rule first** and then make the code obey it.

## Part 1: the rule as a fitness function

Write `violations(graph, root)` in `fitness/hexagonalRules.ts` over the graph of `scan(root)`.
It returns every forbidden use as `"<from> -> <to>"`, sorted, without duplicates:

1. a file in `root/domain` uses a file in `root/application`, in `root/adapters`, or a file
   directly in `root` (the composition root);
2. a file in `root/application` uses a file in `root/adapters` or directly in `root`;
3. a file in the domain or the application uses `ambient`. That is the one name the scan gives
   to the console, the system clock and the environment (`console`, `new Date()`, `process`):
   all of them belong outside.

"In a folder" includes its subfolders. "Directly in `root`" means that the file's folder **is**
`root`. Adapters and the composition root may use anything.

## Part 2: the hexagon

| Type | What it does |
| --- | --- |
| port `Books` in `library/domain/ports.ts` |  None` |
| port `Loans` | `byMember(memberId): Loan[]`, `byIsbn(isbn)`, `add(loan)`, `remove(isbn)` |
| port `Notifier` | `send(memberId, message)` |
| `LoanPolicy` in the domain | `checkCanBorrow(current, today)`, where `current` is the member's list of loans: a member with an overdue loan is refused with `"member has an overdue loan"`, then a member with 3 loans with `"member has 3 loans"` (both a `LoanRefusedError`); `dueDate(borrowedOn)` is 14 days later |
| `BorrowBook` in the application | `new BorrowBook(books, loans, notifier, today)`; `borrow(memberId, isbn): Loan` |
| `ReturnBook` in the application | `new ReturnBook(loans, notifier, today)`; `giveBack(isbn): number` returns the late fee in cents |
| `adapters` | `InMemoryBooks`, `InMemoryLoans` (with **no** exported instance) and `ConsoleNotifier` provide the three ports |
| `library/app.ts` | `createLibrary(today, notifier)`: one `InMemoryBooks`, one `InMemoryLoans`, both use cases |

The clock is a dependency too. `today` is a function that returns the current date as an ISO
string (`"2026-03-01"`), the type `Today` of `library/domain/dates.ts`. That file also has
`addDays` and `daysBetween`, and ISO dates compare correctly as strings.

`Book`, `Loan` (with `isOverdue` and `lateFeeCents`) and the refusal keep their shape. The
rules, today taken from the clock:

- `borrow`: an unknown book throws `RangeError` with `"unknown book <isbn>"`; a book already
  lent is refused with `"already on loan: <isbn>"`; then the policy decides. The loan runs from
  today to the policy's due date, is added, and the member gets `"Due back on <date>"` (ISO
  date).
- `giveBack`: a book that is not lent throws `RangeError` with `"not on loan: <isbn>"`. The
  loan is removed; the fee is 25 cents per day after the due date, at most 1000; if it is not
  zero the member gets `"Late fee: <fee> cents"`.

## What the grading tests check

- Your rule on small graphs, for each of the three cases and the uses that are allowed.
- The library's own graph: the three rules hold, the scan sees the library, and there is no
  global `InMemoryLoans`.
- Every borrowing and return rule, with a clock the tests move and a notifier they read.

The visible tests describe the target design, so they do not compile until the ports exist.
