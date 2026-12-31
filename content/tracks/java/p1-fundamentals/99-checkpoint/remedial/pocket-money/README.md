# Pocket Money

Practice for *Checkpoint 1*. A month of pocket money is a list of entries. Amounts are in **cents**
(`long`).

## 1. The records

`Entry` is a sealed interface with three records: `Earned(String from, long cents)`,
`Spent(String category, long cents)` and `Moved(long cents)` (into a piggy bank).

- The compact constructor of each one throws `IllegalArgumentException` when `cents <= 0`. `Earned` and
  `Spent` also refuse a `null` or blank text, and **strip** it.
- `Month(String name, List<Entry> entries)` keeps an **unmodifiable copy** of the list, so later changes
  to the caller's list do not reach it.

## 2. `Wallet`

- `balance(month)`: what was earned, minus what was spent and moved. It may be negative.
- `describe(entry)`: `"+500 from grandma"`, `"-120 for snacks"` or `"-300 to the piggy bank"`.
- `spentByCategory(month)`: category → cents spent, **sorted by category**.
- `biggest(month)`: the `Spent` with the most cents, the **first** one on a tie, or `null` when nothing
  was spent.

Use a `switch` over `Entry` with record patterns and **no `default`**. For `biggest`, use `instanceof`
with a pattern: `if (entry instanceof Spent spent && ...)`.

```java
var march = new Month("March", List.of(
        new Earned("grandma", 500), new Spent("snacks", 120), new Moved(300)));
Wallet.balance(march)                               == 80
Wallet.describe(new Spent(" snacks ", 120))         == "-120 for snacks"
Wallet.spentByCategory(march)                       == {snacks=120}
```

> Tip: `List.copyOf`, `TreeMap`, `map.merge(key, cents, Long::sum)`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
