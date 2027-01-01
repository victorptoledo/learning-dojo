# Library Loans (Go)

`dojo/library` lends books. Its packages look right (`domain`, `application`, `adapters`), but
the arrows do not: the use cases read a global `adapters.DefaultLoans` and print to the
console, and everything, the loan policy included, asks `time.Now()`, so no test can say "it is
the 1st of March". You will **write the rule first** and then make the code obey it.

## Part 1: the rule as a fitness function

Write `fitness.HexagonalViolations(graph, root)` in `fitness/hexagonal_rules.go` over the graph
of `fitness.Scan(root)`. It returns every forbidden use as `"<from> -> <to>"`, sorted, without
duplicates:

1. a package in `root/domain` uses a package in `root/application`, in `root/adapters`, or
   `root` itself (the composition root);
2. a package in `root/application` uses a package in `root/adapters` or `root` itself;
3. a package in the domain or the application uses `ambient`. That is the one name the scan
   gives to the console, the system clock and the environment (`fmt.Print`, `time.Now`, `log`,
   `os`): all of them belong outside.

"In a package" means the package itself or one below it. Adapters and the composition root may
use anything.

## Part 2: the hexagon

| Type | What it does |
| --- | --- |
| port `domain.Books` | `Book? Find(string isbn)` |
| port `domain.Loans` | `ByMember(memberID) []Loan`, `ByISBN(isbn) (Loan, bool)`, `Add(loan)`, `Remove(isbn)` |
| port `domain.Notifier` | `Send(memberID, message)` |
| `domain.LoanPolicy` | `CheckCanBorrow(current, today) error`, where `current` is the member's list of loans: a member with an overdue loan is refused with `"member has an overdue loan"`, then a member with 3 loans with `"member has 3 loans"` (both a `domain.LoanRefusedError`); `DueDate(borrowedOn)` is 14 days later |
| `application.BorrowBook` | `application.NewBorrowBook(books, loans, notifier, now)`; `Borrow(memberID, isbn) (domain.Loan, error)` |
| `application.ReturnBook` | `application.NewReturnBook(loans, notifier, now)`; `GiveBack(isbn) (int64, error)` returns the late fee in cents |
| `adapters` | `InMemoryBooks`, `InMemoryLoans` (with **no** package-level instance) and `ConsoleNotifier` provide the three ports |
| `dojo/library` | `library.New(now, notifier)`: one `InMemoryBooks`, one `InMemoryLoans`, both use cases |

The clock is a dependency too. `now` is a `func() time.Time`, so `time.Now` itself fits.
`domain.Day(t)` is given and turns a time into its UTC date (midnight, UTC); every date of a
loan is such a day.

`Book`, `Loan` (with `IsOverdue` and `LateFeeCents`) and the refusal keep their shape. The
rules, today taken from the clock:

- `Borrow`: an unknown book returns an error with `"unknown book <isbn>"`; a book already lent
  is refused with `"already on loan: <isbn>"`; then the policy decides. The loan runs from
  today to the policy's due date, is added, and the member gets `"Due back on <date>"` (ISO
  date).
- `GiveBack`: a book that is not lent returns an error with `"not on loan: <isbn>"`. The loan
  is removed; the fee is 25 cents per day after the due date, at most 1000; if it is not zero
  the member gets `"Late fee: <fee> cents"`.

## What the grading tests check

- Your rule on small graphs, for each of the three cases and the uses that are allowed.
- The library's own graph: the three rules hold, the scan sees the library, and there is no
  global `InMemoryLoans`.
- Every borrowing and return rule, with a clock the tests move and a notifier they read.

The visible tests describe the target design, so they do not compile until the ports exist.
