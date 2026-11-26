# Hexagonal Transfer (TypeScript)

`domain/transferService.ts` moves money between accounts. It reaches straight into a global map
(`ACCOUNTS` in `adapters/inMemoryBank.ts`), parses the strings of a 2009 rate feed, and prints
to the console. Worse, it debits before it has checked everything: a transfer to an unknown
account, or between currencies the feed cannot price, takes the money and loses it.

Refactor it to **ports and adapters** at the scale of one use case:

- the domain (`domain/`) defines the **ports** it needs, as interfaces in its own terms;
- **adapters** (`adapters/`) implement them: an in-memory repository with transactions, an
  **anti-corruption layer** over the feed, and a console log;
- a **unit of work** makes the two writes of a transfer commit together or not at all;
- one **composition root** (`app.ts`) is the only module that knows both sides.

`legacy/fxFeed.ts` is a library: do not change it. `domain/rounding.ts` gives you
`roundHalfEven(value, decimals)`; keep using it (a real bank would use a decimal library).

## The target design

| Where | What |
| --- | --- |
| `domain/model.ts` | `class Account(id, currency, balanceCents)`, frozen; `withdraw(cents)` returns a new account or throws `InsufficientFundsError("insufficient funds in <id>")`; `deposit(cents)` returns a new account. `interface Transfer { from, to, debitedCents, creditedCents, rate }`. |
| `domain/ports.ts` | `interface Accounts { find(id): Account | undefined; save(account): void }`, `interface ExchangeRates { rate(from, to): number }` (throws `RateUnavailableError`), `interface Transactions { inTransaction<T>(work: () => T): T }` (saves inside `work` commit together, or are all undone if it throws), `interface TransferLog { record(transfer): void }` |
| `domain/transferService.ts` | `new TransferService(accounts, rates, transactions, log)` and `transfer(fromId, toId, cents): Transfer` |
| `adapters/inMemoryBank.ts` | `class InMemoryBank implements Accounts, Transactions`: `open(account)` (an existing id throws a `RangeError`), `save` replaces a known account, `inTransaction` restores a snapshot when the work throws, then rethrows |
| `adapters/legacyFxRates.ts` | `class LegacyFxRates implements ExchangeRates`, built with the feed: asks for `from + to`; on `"N/A"` asks for `to + from` and returns `roundHalfEven(1 / rate, 6)`; both `"N/A"` throws `RateUnavailableError` |
| `adapters/consoleTransferLog.ts` | `ConsoleTransferLog` prints the transfer |
| `app.ts` | `transferService(bank, feed)` wires the real adapters |

`TransferService.transfer` rules:

- `cents <= 0` or the same account on both sides throws a `RangeError`.
- Inside one transaction: load both accounts (unknown → `RangeError("unknown account: <id>")`),
  take the rate (`1` for the same currency, **without** asking `ExchangeRates`), compute the
  credit as `roundHalfEven(rate * cents)`, then save the withdrawn and the deposited account.
- Only after the transaction commits, record the transfer in the log and return it.

## What the grading tests check

- Conversions with the feed's rates, inverted pairs, and the money coming back through an
  inverted rate; no rate lookup for same-currency transfers.
- Every failure (no rate, no funds, unknown account, bad amount) leaves every balance alone and
  logs nothing; if the **second** save fails, the transaction undoes the first one.
- The four ports are interfaces in `domain/ports.ts`, and `TransferService` holds the four
  objects it is given and nothing else.
- The dependency rule, read from your imports: no file in `domain/` imports from `../adapters`,
  `../legacy` or `../app`, names `InMemoryBank` or `LegacyFxFeed`, or uses `console`; only
  `adapters/`, `legacy/` and `app.ts` mention the feed.

The visible tests describe the target design, so they do not type-check until the ports and
adapters exist. Start with the ports, then move code into the adapters.
