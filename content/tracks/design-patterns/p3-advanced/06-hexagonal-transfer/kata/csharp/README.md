# Hexagonal Transfer (C#)

`Dojo.Domain.TransferService` moves money between accounts. It reaches straight into a global
dictionary (`InMemoryBank.Accounts`), parses the strings of a 2009 rate feed, and prints to the
console. Worse, it debits before it has checked everything: a transfer to an unknown account,
or between currencies the feed cannot price, takes the money and loses it.

Refactor it to **ports and adapters** at the scale of one use case:

- the domain (`Dojo.Domain`, folder `Domain/`) defines the **ports** it needs, as interfaces in
  its own terms;
- **adapters** (`Dojo.Adapters`, folder `Adapters/`) implement them: an in-memory repository
  with transactions, an **anti-corruption layer** over the feed, and a console log;
- a **unit of work** makes the two writes of a transfer commit together or not at all;
- one **composition root** (`App.cs`) is the only place that knows both sides.

`Dojo.Legacy.LegacyFxFeed` is a library: do not change it.

## The target design

| Type | What it does |
| --- | --- |
| `Domain.Account` | a **record** `(string Id, string Currency, long BalanceCents)`; `Withdraw(cents)` returns a new account or throws `InsufficientFundsException($"insufficient funds in {Id}")`; `Deposit(cents)` returns a new account |
| `Domain.Transfer` | record `(string From, string To, long DebitedCents, long CreditedCents, decimal Rate)` |
| port `Domain.IAccounts` | `Account? Find(string id)`, `void Save(Account account)` |
| port `Domain.IExchangeRates` | `decimal Rate(string from, string to)`; throws `RateUnavailableException` |
| port `Domain.ITransactions` | `T InTransaction<T>(Func<T> work)`: saves inside `work` commit together, or are all undone if it throws |
| port `Domain.ITransferLog` | `void Record(Transfer transfer)` |
| `Domain.TransferService` | `TransferService(IAccounts, IExchangeRates, ITransactions, ITransferLog)`; `Transfer Transfer(string fromId, string toId, long cents)` |
| `Adapters.InMemoryBank : IAccounts, ITransactions` | `Open(Account)` adds an account (an existing id throws `ArgumentException`); `Save` replaces a known account; `InTransaction` restores a snapshot when the work throws, then rethrows |
| `Adapters.LegacyFxRates : IExchangeRates` | `LegacyFxRates(LegacyFxFeed feed)`. Asks for `from + to`; if the answer is `"N/A"`, asks for `to + from` and returns `Math.Round(1m / rate, 6, MidpointRounding.ToEven)`; if both are `"N/A"`, throws `RateUnavailableException` |
| `Adapters.ConsoleTransferLog : ITransferLog` | prints the transfer |
| `Dojo.App` | `static TransferService TransferService(InMemoryBank bank, LegacyFxFeed feed)` wires the real adapters |

`TransferService.Transfer` rules:

- `cents <= 0` or the same account on both sides throws `ArgumentException`.
- Inside one transaction: load both accounts (unknown → `ArgumentException($"unknown account:
  {id}")`), take the rate (`1m` for the same currency, **without** asking `IExchangeRates`),
  compute the credit as `rate × cents` rounded `ToEven`, then save the withdrawn and the
  deposited account.
- Only after the transaction commits, record the transfer in the log and return it.

## What the grading tests check

- Conversions with the feed's rates, inverted pairs, and the money coming back through an
  inverted rate; no rate lookup for same-currency transfers.
- Every failure (no rate, no funds, unknown account, bad amount) leaves every balance alone and
  logs nothing; if the **second** save fails, the transaction undoes the first one.
- The four ports are interfaces in `Dojo.Domain`, and `TransferService` holds its four ports
  and nothing else.
- The dependency rule, by reading your sources: no file in `Domain/` mentions `Dojo.Adapters`,
  `Dojo.Legacy`, `InMemoryBank`, `LegacyFxFeed` or `Console.`; only `Adapters/`, `Legacy/` and
  `App.cs` mention the feed.

The visible tests describe the target design, so the project does not compile until the ports
and adapters exist. Start with the ports, then move code into the adapters.
