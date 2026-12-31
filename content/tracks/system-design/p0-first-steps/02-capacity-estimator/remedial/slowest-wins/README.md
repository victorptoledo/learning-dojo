# The Slowest One Wins

Practice for *Capacity Estimator*. A page asks many servers at the same time and is ready when the **last** answer is there. So the rare slow answers matter much more than the average. Write `TailLatency`.

| Method | Returns |
| --- | --- |
| `average(int... millis)` | the mean, as a `double` |
| `percentile(double p, int... millis)` | the value at the place `ceil(p / 100 * count)` of the sorted values, counted from 1. For `p` 0 it is the smallest one. The caller's array does not change |
| `slowPages(double slowServer, int servers)` | the part of the pages that wait for at least one slow answer, when each server is slow with the probability `slowServer`, independently: `1 - (1 - slow)^servers` |
| `mostServers(double slowServer, double slowPage)` | the largest number of servers with which at most `slowPage` of the pages are slow |
| `slowAfterHedge(double slowServer)` | asks a second server when the first one is slow: the probability that both are slow |

No values at all, or a percentile outside 0 to 100: `IllegalArgumentException`.

With 1 % slow answers and 100 servers, 63 % of the pages are slow. `mostServers(0.01, 0.05)` says that you may ask only 5. With a hedged request it is 512. This small calculation is the reason for many designs with fewer calls, copies and time limits.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
