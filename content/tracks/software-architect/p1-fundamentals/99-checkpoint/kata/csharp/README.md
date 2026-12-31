# Library Loans (C#)

`Dojo.Library` lends books. Its namespaces look right (`Domain`, `Application`, `Adapters`),
but the arrows do not: the loan policy reads a static `InMemoryLoans.Instance`, the use cases
create their adapters and write to the console, and everything asks `DateTime.Now`, so no test
can say "it is the 1st of March". You will **write the rule first** and then make the code obey
it.

## Part 1: the rule as a fitness function

Write `HexagonalRules.Violations(graph, root)` in `Fitness/HexagonalRules.cs` over the graph of
`ClassGraph.Scan(root)`. It returns every forbidden use as `"<from> -> <to>"`, sorted, without
duplicates:

1. a type in `root.Domain` uses a type in `root.Application`, in `root.Adapters`, or a type
   directly in `root` (the composition root);
2. a type in `root.Application` uses a type in `root.Adapters` or directly in `root`;
3. a type in the domain or the application uses `ambient`. That is the one name the scan gives
   to the console, the system clock and the environment (`Console`, `DateTime.Now`,
   `TimeProvider.System`, `Environment`): all of them belong outside.

"In a namespace" includes nested namespaces. "Directly in `root`" means that the type's
namespace **is** `root`. Adapters and the composition root may use anything.

## Part 2: the hexagon

| Type | What it does |
| --- | --- |
| port `Domain.IBooks` | `Find(isbn): Book or undefined` |
| port `Domain.ILoans` | `ByMember(memberId)`, `ByIsbn(isbn)`, `Add(loan)`, `Remove(isbn)` |
| port `Domain.INotifier` | `Send(memberId, message)` |
| `Domain.LoanPolicy` | `CheckCanBorrow(current, today)`, where `current` is the member's list of loans: a member with an overdue loan is refused with `"member has an overdue loan"`, then a member with 3 loans with `"member has 3 loans"` (both a `LoanRefusedException`); `DueDate(borrowedOn)` is 14 days later |
| `Application.BorrowBook` | `new BorrowBook(books, loans, notifier, clock)`; `Loan Borrow(memberId, isbn)` |
| `Application.ReturnBook` | `new ReturnBook(loans, notifier, clock)`; `long GiveBack(isbn)` returns the late fee in cents |
| `Adapters` | `InMemoryBooks`, `InMemoryLoans` (with **no** static instance) and `ConsoleNotifier` provide the three ports |
| `Dojo.Library.App` | `App.Create(clock, notifier)`: one `InMemoryBooks`, one `InMemoryLoans`, both use cases |

The clock is a dependency too. `clock` is a `TimeProvider`, .NET's own abstraction of time.
Today is the UTC date of `clock.GetUtcNow()`, as a `DateOnly`.

`Book`, `Loan` (with `IsOverdue` and `LateFeeCents`) and the refusal keep their shape. The
rules, today taken from the clock:

- `Borrow`: an unknown book throws `ArgumentException` with `"unknown book <isbn>"`; a book
  already lent is refused with `"already on loan: <isbn>"`; then the policy decides. The loan
  runs from today to the policy's due date, is added, and the member gets
  `"Due back on <date>"` (ISO date).
- `GiveBack`: a book that is not lent throws `ArgumentException` with `"not on loan: <isbn>"`.
  The loan is removed; the fee is 25 cents per day after the due date, at most 1000; if it is
  not zero the member gets `"Late fee: <fee> cents"`.

## What the grading tests check

- Your rule on small graphs, for each of the three cases and the uses that are allowed.
- The library's own graph: the three rules hold, the scan sees the library, and there is no
  global `InMemoryLoans`.
- Every borrowing and return rule, with a clock the tests move and a notifier they read.

The visible tests describe the target design, so they do not compile until the ports exist.
