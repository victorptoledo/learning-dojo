# Sampling: Keeping the Traces That Matter

A service with 5,000 requests per second and 20 spans each makes 8.6 billion spans a day. Nearly all of
them say the same thing: it worked, as usual. **Sampling** keeps a part that can stand for the
whole, plus the unusual ones, which are the ones you will look for.

## Head sampling

The decision is made **at the start** of the trace, at the first service, and travels in the `sampled`
flag of `traceparent`. Every service below obeys it.

- Cheap: an unsampled request costs almost nothing anywhere.
- Simple: no state, no waiting.
- Blind: nobody knows yet whether the request will fail or be slow. At 1%, 99% of your errors have no
  trace.

The usual setting is `parentbased_traceidratio`: follow the parent's decision and, if there is none,
decide from the trace ID.

## One decision per trace

If each service threw its own dice at 10%, a trace over three services would be complete once in a
thousand times. The decision has to be **consistent**, and there are two ways: carry it (the flag),
or compute it so that everyone gets the same answer.

The second works because the trace ID is random and shared. Turn part of it into a number between 0 and
1, and keep the trace if the number is below the ratio. There is a bonus: a service that samples at 5%
keeps a **subset** of what another keeps at 20%, so the traces they share are complete.

OpenTelemetry writes the sampling threshold in the `tracestate` header, so later stages know how
likely this trace was to be kept.

## Tail sampling

The decision is made **at the end**, in a Collector that has held all the spans for some seconds:

```yaml
tail_sampling:
  decision_wait: 10s
  policies:
    - { name: errors, type: status_code, status_code: { status_codes: [ERROR] } }
    - { name: slow, type: latency, latency: { threshold_ms: 2000 } }
    - { name: baseline, type: probabilistic, probabilistic: { sampling_percentage: 5 } }
```

A trace is kept if any policy wants it. Always include a baseline: without normal traces, you have
nothing to compare the bad ones with.

| | Head | Tail |
| --- | --- | --- |
| Decides | at the first span | after `decision_wait` |
| Can keep all errors | no | yes |
| Cost in the services | only for sampled traces | for **every** trace: created, sent and held |
| State | none | all spans in memory: rate × wait |
| Scaling | nothing to do | route by trace ID to one instance |

Memory is easy to estimate: 100,000 spans per second × 10 s × 1 KB is 1 GB. A trace longer than the wait is
decided on what has arrived. Late spans need a memory of past decisions (`decision_cache`), or they
become new, broken traces.

Many systems use both: head sampling at, say, 25% to cut the load, then tail sampling on what is left.
Then "all errors" means all errors within that 25%. Say so on the dashboard.

## Counting what you no longer have

If you keep 1 in 20 normal traces and all the errors, the stored data shows a frightening error rate.
Give each kept trace a **weight** of `1 / probability`:

```text
kept: 100 errors at 100%   → weight 1  → 100
kept:  50 normal at 5%     → weight 20 → 1000
estimated requests = 1100, error rate = 9.1%, and not 100/150 = 67%
```

When a trace satisfies several policies, its probability is the highest of them: an error is kept at
100%, even if the baseline would have dropped it.

The estimate is noisy when few traces are kept. That is why request counts and durations should come
from **metrics made before sampling**, in the service or with `span_metrics`. Use traces to explain and
metrics to count.

## What not to sample

- **Metrics:** they are aggregates already.
- **Audit and billing events:** one lost is a legal or money problem. They need delivery guarantees, and
  not a telemetry pipeline.
- **Rare and precious traffic:** a job that runs once a day, or a customer you are debugging now. Add a
  policy by attribute.

Logs can be sampled too, with the same two ideas: keep all the errors, and decide by trace ID so that a
kept trace has all of its logs.

## Summary

- Head is cheap and blind; tail sees everything and pays for it in memory and traffic.
- One decision per trace, carried in the flag or computed from the trace ID.
- Weight what you keep by 1 / probability, and take counts from metrics made before sampling.
- Keep a baseline of normal traces, and never sample audit data.

## Further reading

- OpenTelemetry, "Sampling": <https://opentelemetry.io/docs/concepts/sampling/>
- OpenTelemetry, "Probability sampling with tracestate": <https://opentelemetry.io/docs/specs/otel/trace/tracestate-probability-sampling/>
- Tail sampling processor: <https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/processor/tailsamplingprocessor>
- *Observability Engineering*, chapter "Cheap and Accurate Enough: Sampling" (O'Reilly, 2022)
