Add canary releases: the new version takes a growing share of traffic while it is compared
with the old one.

A `CanaryPolicy` has `steps` (traffic percentages, such as 1, 5, 25, 100), `minRequests`,
`maxErrorRateIncrease` (absolute, 0.005 is half a point) and `maxLatencyRatio`.

**`analyse(policy, weight, baseline, canary)`**, for the current weight (one of the steps, or an
`Error` `50% is not a step`):

1. fewer canary requests than `minRequests`: `{ action: "wait", reason: "120 of 500 requests" }`;
2. canary error rate minus baseline error rate (0 with no baseline requests) above the limit:
   `rollback`, `error rate 0.75% vs 0.20%` (two decimals);
3. canary p99 over baseline p99 above the ratio (when the baseline has a p99):
   `rollback`, `p99 481 ms vs 400 ms`;
4. otherwise `{ action: "promote", to: <next step> }`, or `{ action: "done" }` at the last one.

**`rollout(policy, observe, maxChecks = 100)`** runs the train from the first step: call
`observe(weight)` for the samples, analyse, log `1%: wait (…)`, `1%: promote to 5%`, `5%:
rollback (…)` or `100%: done`, and stop at a rollback or done. After `maxChecks` checks, log
`1%: gave up after 3 checks` and stop.
