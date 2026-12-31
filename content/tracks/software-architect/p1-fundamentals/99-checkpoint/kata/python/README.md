# Library Loans (Python)

`library` lends books. Its packages look right (`domain`, `application`, `adapters`), but the
arrows do not: the loan policy reads a module-level `INSTANCE` of `InMemoryLoans`, the use
cases create their adapters and print to the console, and everything asks `date.today()`, so no
test can say "it is the 1st of March". You will **write the rule first** and then make the code
obey it.

## Part 1: the rule as a fitness function

Write `violations(graph, root)` in `fitness/hexagonal_rules.py` over the graph of
`import_graph.scan(root)`. It returns every forbidden use as `"<from> -> <to>"`, sorted,
without duplicates:

1. a module in `root.domain` uses a module in `root.application`, in `root.adapters`, or a
   module directly in `root` (the composition root);
2. a module in `root.application` uses a module in `root.adapters` or directly in `root`;
3. a module in the domain or the application uses `ambient`. That is the one name the scan
   gives to the console, the system clock and the environment (`print`, `date.today()`, `os`):
   all of them belong outside.

"In a package" means the package itself or a name that continues after a dot, so subpackages
count. "Directly in `root`" means that the module's package **is** `root`. Adapters and the
composition root may use anything.

## Part 2: the hexagon

| Type | What it does |
| --- | --- |
| port `Books` in `library/domain/ports.py` | `find(isbn) -> Book  |
| port `Loans` | `by_member(member_id) -> list[Loan]`, `by_isbn(isbn)`, `add(loan)`, `remove(isbn)` |
| port `Notifier` | `send(member_id, message)` |
| `domain.loan_policy.LoanPolicy` | `check_can_borrow(current, today)`, where `current` is the member's list of loans: a member with an overdue loan is refused with `"member has an overdue loan"`, then a member with 3 loans with `"member has 3 loans"` (both a `LoanRefusedError`); `due_date(borrowed_on)` is 14 days later |
| `application.borrow_book.BorrowBook` | `BorrowBook(books, loans, notifier, today)`; `borrow(member_id, isbn) -> Loan` |
| `application.return_book.ReturnBook` | `ReturnBook(loans, notifier, today)`; `give_back(isbn) -> int` returns the late fee in cents |
| `adapters` | `InMemoryBooks`, `InMemoryLoans` (with **no** module-level instance) and `ConsoleNotifier` provide the three ports |
| `library.app` | `create(today, notifier)`: one `InMemoryBooks`, one `InMemoryLoans`, both use cases |

The clock is a dependency too. `today` is a `Callable[[], date]`: a function that returns the
current date, so `date.today` itself fits.

`Book`, `Loan` (with `is_overdue` and `late_fee_cents`) and the refusal keep their shape. The
rules, today taken from the clock:

- `borrow`: an unknown book raises `ValueError` with `"unknown book <isbn>"`; a book already
  lent is refused with `"already on loan: <isbn>"`; then the policy decides. The loan runs from
  today to the policy's due date, is added, and the member gets `"Due back on <date>"` (ISO
  date).
- `give_back`: a book that is not lent raises `ValueError` with `"not on loan: <isbn>"`. The
  loan is removed; the fee is 25 cents per day after the due date, at most 1000; if it is not
  zero the member gets `"Late fee: <fee> cents"`.

## What the grading tests check

- Your rule on small graphs, for each of the three cases and the uses that are allowed.
- The library's own graph: the three rules hold, the scan sees the library, and there is no
  global `InMemoryLoans`.
- Every borrowing and return rule, with a clock the tests move and a notifier they read.

The visible tests describe the target design, so they fail until the ports exist.
