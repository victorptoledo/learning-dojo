# Hexagonal Transfer (Go)

`domain.TransferMoney` moves money between accounts. It reaches straight into a global map
(`domain.Accounts`), parses the strings of a 2009 rate feed, and prints to the console. Worse,
it debits before it has checked everything: a transfer to an unknown account, or between
currencies the feed cannot price, takes the money and loses it.

Refactor it to **ports and adapters** at the scale of one use case, with Go packages as the
boundaries:

- the domain (package `dojo/bank/domain`) defines the **ports** it needs, as interfaces in its
  own terms;
- **adapters** (package `dojo/bank/adapters`) implement them: an in-memory repository with
  transactions, an **anti-corruption layer** over the feed, and a console log;
- a **unit of work** makes the two writes of a transfer commit together or not at all;
- one **composition root** (`app.go`, package `bank`) is the only place that knows both sides.

`legacy/feed.go` is a library: do not change it. Rates are `float64` with `math.RoundToEven`;
a real bank would use a decimal type, and these amounts stay well inside a float's precision.

## The target design

| Where | What |
| --- | --- |
| `domain/account.go` | `Account{ID, Currency, BalanceCents}` as a value: `Withdraw(cents) (Account, error)` (`ErrInsufficientFunds`) and `Deposit(cents) Account` return new accounts. `Transfer{From, To, DebitedCents, CreditedCents, Rate}`. The global map goes away. |
| `domain/ports.go` | `Accounts` (`Find(id) (Account, bool)`, `Save(Account) error`), `ExchangeRates` (`Rate(from, to) (float64, error)`, an error wrapping `ErrRateUnavailable`) with a `RatesFunc` adapter, `Transactions` (`InTransaction(work func() error) error`: saves inside `work` commit together, or are all undone if it returns an error), `TransferLog` (`Record(Transfer)`) with a `LogFunc` adapter |
| `domain/transfer.go` | `NewTransferService(accounts, rates, transactions, log) *TransferService` and `Transfer(fromID, toID, cents) (Transfer, error)` |
| `adapters/memory.go` | `NewInMemoryBank()`, both `Accounts` and `Transactions`: `Open(account) error` (an existing id is an error), `Save` replaces a known account, `InTransaction` restores a snapshot when the work fails |
| `adapters/fxrates.go` | `NewLegacyFxRates(feed)` over a small `Quoter` interface: asks for `from + to`; on `"N/A"` asks for `to + from` and returns `1 / rate` rounded half-even to 6 places; both `"N/A"` is an error wrapping `ErrRateUnavailable` |
| `adapters/console.go` | `ConsoleTransferLog` prints the transfer |
| `app.go` | `TransferService(bank, feed)` wires the real adapters |

`Transfer` rules:

- `cents <= 0` or the same account on both sides is an error wrapping `ErrInvalidTransfer`.
- Inside one transaction: load both accounts (unknown → the error `unknown account: <id>`,
  wrapping `ErrUnknownAccount`), take the rate (`1` for the same currency, **without** asking
  `ExchangeRates`), compute the credit as `math.RoundToEven(rate * cents)`, then save the
  withdrawn and the deposited account.
- Only after the transaction commits, record the transfer in the log and return it.

## What the grading tests check

- Conversions with the feed's rates, inverted pairs, and the money coming back through an
  inverted rate; no rate lookup for same-currency transfers.
- Every failure (no rate, no funds, unknown account, bad amount) leaves every balance alone and
  logs nothing; if the **second** save fails, the transaction undoes the first one.
- The four ports are interfaces, and `TransferService` has exactly four fields, one per port.
- The dependency rule, read from your imports: no file in `domain/` imports `dojo/bank`,
  `dojo/bank/adapters`, `dojo/bank/legacy` or `os`, or calls `fmt.Print...`; only `adapters/`,
  `legacy/` and `app.go` mention the feed.
- `go vet` and `gofmt` are happy, in every package.

The visible tests in `transfer_test.go` describe the target design, so they do not compile
until the ports and adapters exist. Start with the ports, then move code into the adapters.
