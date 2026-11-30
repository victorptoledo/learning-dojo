Add `static rank(candidates, modules, calls, flows, availability, sloMs) -> List<Ranking>`.
`Ranking.java` is added for you. `candidates` maps a name to a `serviceOf` map.

For each candidate, build its `Split` and collect the reasons against it, in this order:

1. its `shared write: ...` findings, as stage 1 words them (cross reads and orphans are costs,
   not reasons to reject);
2. `flow NAME takes N ms, over SLO` for every flow, in the order given, slower than `sloMs`.

`Ranking(name, accepted, reasons, remoteCalls, worstLatencyMs)`: accepted when there is no
reason; `remoteCalls` is the stage 2 total; `worstLatencyMs` the slowest flow (0 without flows).

Sort: accepted first; then fewer remote calls; then lower worst latency; then by name.

> [!TIP]
> A ranking that says **why** is the useful part: it turns "microservices or not" into "these two
> tables need one owner, and checkout needs one hop less".
