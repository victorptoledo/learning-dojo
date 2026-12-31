# The Loss That Is None

Practice for *Flow Doctor*. `mtr` sends packets with a growing *time to live*, so that each router on the way answers once. It is the most used and the most **misread** tool for networks. Routers have better things to do than to answer: many limit their answers. That looks like loss, and it is none. Write `mtr.py`.

**`parse(text) -> list[Hop]`** reads a report:

```text
HOST: laptop                      Loss%   Snt   Last   Avg  Best  Wrst StDev
  1.|-- 192.168.0.1                0.0%   100    0.5   0.6   0.4   2.1   0.2
  2.|-- ???                       100.0   100    0.0   0.0   0.0   0.0   0.0
  3.|-- ae1.fra.example.net        2.0%   100   12.1  12.4  11.8  30.2   2.0
```

`Hop(number, host, loss, sent, avg, best)`; `host` is `None` for `???`. Other lines are ignored. The `%` can be missing.

**`diagnose(hops) -> list[Finding]`**, with `Finding(kind, hop, text)`, in this order:

1. `unreachable`, when the **last** hop has 100% loss: hop = the last one that has answered (0 without any), text `no answer after 3 (ae1.fra.example.net)`, or `no answer from the start`. A firewall can do that too. Then there is no finding `loss`.
2. `loss`, when the last hop has more than **1%** loss. Loss is real only when it stays **until the end**. So go back from the end as long as the hops have at least **half** of the final loss. Skip the hops that are `???`. The first hop of this row is where it begins: `5.0% loss from 4 (x)`, with the loss of the last hop.
3. `slow`: the largest real jump of the delay. For each hop that has answered, look at the lowest `best` from this hop **to the end**: a high value that is lower later was only a busy router. The delay of a link is the difference of these numbers between neighbours that have answered (before the first one it is 0). When the largest one is more than **50** ms: `80.0 ms between 4 (x) and 5 (y)`, with hop = the second one. `between you and 1 (x)` for the first. The same size: the first jump.
4. `harmless`, one for each hop, not the last one, with more than 1% loss (but not 100%) that is not part of a real loss: `4 (x) limits its answers`.

An empty list means that all is well, or there are no hops at all. Numbers in the texts have one digit after the point.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
