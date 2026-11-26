# Hexagonal Transfer (Python)

`domain/transfer_service.py` moves money between accounts. It reaches straight into a global
dict (`adapters.in_memory_bank.ACCOUNTS`), parses the strings of a 2009 rate feed, and prints
to the console. Worse, it debits before it has checked everything: a transfer to an unknown
account, or between currencies the feed cannot price, takes the money and loses it.

Refactor it to **ports and adapters** at the scale of one use case:

- the domain (`domain/`) defines the **ports** it needs, as `Protocol`s in its own terms;
- **adapters** (`adapters/`) implement them: an in-memory repository with transactions, an
  **anti-corruption layer** over the feed, and a console log;
- a **unit of work** makes the two writes of a transfer commit together or not at all;
- one **composition root** (`app.py`) is the only module that knows both sides.

`legacy/fx_feed.py` is a library: do not change it.

## The target design

| Where | What |
| --- | --- |
| `domain/model.py` | `Account(account_id, currency, balance_cents)`, a frozen dataclass; `withdraw(cents)` returns a new account or raises `InsufficientFunds(f"insufficient funds in {id}")`; `deposit(cents)` returns a new account. `Transfer(from_id, to_id, debited_cents, credited_cents, rate)`, frozen, `rate` a `Decimal`. |
| `domain/ports.py` | four `@runtime_checkable` Protocols: `Accounts` (`find(id) -> Account | None`, `save(account)`), `ExchangeRates` (`rate(source, target) -> Decimal`, raises `RateUnavailable`), `Transactions` (`in_transaction(work)`: saves inside `work` commit together, or are all undone if it raises), `TransferLog` (`record(transfer)`) |
| `domain/transfer_service.py` | `TransferService(accounts, rates, transactions, log)` and `transfer(from_id, to_id, cents) -> Transfer` |
| `adapters/in_memory_bank.py` | `InMemoryBank`, both `Accounts` and `Transactions`: `open(account)` (an existing id raises `ValueError`), `save` replaces a known account, `in_transaction` restores a snapshot when the work raises, then re-raises |
| `adapters/legacy_fx_rates.py` | `LegacyFxRates(feed)`: asks for `source + target`; on `"N/A"` asks for `target + source` and returns `1 / rate` (16 digits, then 6 places, `ROUND_HALF_EVEN`); both `"N/A"` raises `RateUnavailable` |
| `adapters/console_transfer_log.py` | `ConsoleTransferLog` prints the transfer |
| `app.py` | `transfer_service(bank, feed)` wires the real adapters |

`TransferService.transfer` rules:

- `cents <= 0` or the same account on both sides raises `ValueError`.
- Inside one transaction: load both accounts (unknown → `ValueError(f"unknown account: {id}")`),
  take the rate (`Decimal(1)` for the same currency, **without** asking `ExchangeRates`),
  compute the credit as `rate × cents` rounded `ROUND_HALF_EVEN`, then save the withdrawn and
  the deposited account.
- Only after the transaction commits, record the transfer in the log and return it.

## What the grading tests check

- Conversions with the feed's rates, inverted pairs, and the money coming back through an
  inverted rate; no rate lookup for same-currency transfers.
- Every failure (no rate, no funds, unknown account, bad amount) leaves every balance alone and
  logs nothing; if the **second** save fails, the transaction undoes the first one.
- The four ports are Protocols, and `TransferService` holds the four objects it is given and
  nothing else.
- The dependency rule, read from your imports: no module in `domain/` imports `adapters`,
  `legacy` or `app`, names `InMemoryBank` or `LegacyFxFeed`, or calls `print`; only
  `adapters/`, `legacy/` and `app.py` mention the feed.

The visible tests describe the target design, so they fail to import until the ports and
adapters exist. Start with the ports, then move code into the adapters.
