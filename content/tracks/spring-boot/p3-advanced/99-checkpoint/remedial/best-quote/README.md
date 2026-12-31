# The Best Quote

Practice for *Checkpoint 3*. A shop asks its suppliers for a price. Each answer takes a while and some never come. Asking one after the other adds up all the waiting, so ask them **at the same time**.
`Supplier` and `Quote` are done.

**`AsyncConfig`**: a bean `quoteExecutor`, a `ThreadPoolTaskExecutor` with 4 threads (`corePoolSize` and `maxPoolSize`), a queue for 20 tasks and the thread name prefix `quote-`. A pool without a limit
lets one busy day take all the memory.

**`QuoteDesk.best(product)`** returns the cheapest quote, or an empty `Optional`:

- ask every supplier in the injected list on the `quoteExecutor` (`CompletableFuture.supplyAsync(…, executor)`);
- a supplier that throws, or that needs longer than **300 ms** (`orTimeout`), is left out. The others still count;
- start **all** the calls before you wait for the first one. A stream that calls `supplyAsync` and then `join` in the same pipeline waits for each supplier in turn;
- with the same price, the supplier whose name comes first wins.

**The metric**: count each answer in the counter `supplier.answers` of the injected `MeterRegistry`, with the tags `supplier` (its name) and `result`: `ok`, `timeout` (a `TimeoutException`) or `error`.
Keep the product out of the tags: every new value makes a new time series.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
