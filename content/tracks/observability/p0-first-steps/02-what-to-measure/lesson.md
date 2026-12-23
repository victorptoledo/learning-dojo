# What to Measure: Golden Signals, RED and USE

A web framework, a database driver and an operating system can hand you thousands of metrics on
day one. Almost none of them tells you whether customers are fine. Three short checklists help
you choose.

## Symptoms and causes

A **symptom** is what users notice: pages fail, pages are slow, data is old. A **cause** is a
reason it might happen: a full disk, a busy CPU, a slow query. Measure symptoms first. There are few of
them and they never go out of date, while causes are endless and most never hurt anybody.

## The four golden signals

Google's SRE book names four things to watch on anything that serves users:

| Signal | Question | Example |
| --- | --- | --- |
| **Latency** | how long does it take? | time to answer `GET /search` |
| **Traffic** | how much is asked of it? | requests per second |
| **Errors** | how much of it fails? | share of responses that are 5xx |
| **Saturation** | how full is it? | queue length, connection pool in use |

Keep the latency of failures apart from the latency of successes. A service that fails in 2 ms
looks fast on a chart that mixes them.

## RED for services

**RED** is the short version for anything that handles requests:

- **Rate:** requests per second.
- **Errors:** how many of them fail, best shown as a ratio.
- **Duration:** how the time is distributed.

Every service gets the same three panels, so anyone on call can read a service they have never
seen. RED also fits consumers of a queue: messages per second, failed messages, processing time.
Queues need one more number, the **age of the oldest message**, because a stopped consumer has
no errors and no slow requests.

## USE for resources

Brendan Gregg's **USE** method is for things that are consumed: CPUs, memory, disks, networks,
thread pools, connection pools. For every resource, ask for:

- **Utilisation:** how busy it is, as a share of time or capacity.
- **Saturation:** how much work is waiting because it is busy.
- **Errors:** how many operations failed.

Saturation matters more than it looks. A pool with 10 of 10 connections in use may be perfectly
fine. The same pool with 40 threads waiting for a connection explains your latency.

> [!TIP]
> RED tells you a service is unwell. USE tells you which resource under it is the reason. Go from
> the first to the second, not the other way round.

## Averages hide people

Ten requests take these times in milliseconds:

```text
40  40  45  45  50  50  50  55  60  4000
```

- The **mean** is 443.5 ms. No request took anything like that.
- The **median** (p50) is 50 ms: half of the requests are at or below it.
- The **p90** is 60 ms, and the **p99** is 4000 ms: somebody waited four seconds.

The **p-th percentile** is the value that p% of the observations do not exceed. The simplest
definition is *nearest rank*: sort the values and take the one at position `ceil(p / 100 * n)`,
counting from 1.

Percentiles have two rules that are easy to break:

1. **They cannot be averaged.** The mean of the p99 of ten servers is not the p99 of the service.
2. **They need enough data.** The p99 of 20 requests is just the slowest one.

A page that makes 50 calls almost surely meets the slow 1% of at least one service: the chance
is `1 - 0.99^50`, about 39%. The tail is not a rare customer; it is often your biggest one.

## Error ratio, not error count

"120 errors" means nothing alone. Out of 200 requests it is a disaster, and out of 2 million it is
noise. Show errors as a **share of valid requests**, and decide what counts:

- a 500 is your failure;
- a 404 for a mistyped address is not;
- a 429 is on purpose, but if a paying customer sees it often, it is your failure too.

## Summary

- Measure symptoms before causes: latency, traffic, errors, saturation.
- RED for each service, USE for each resource below it, and message age for queues.
- Look at percentiles, never average them, and beware of small samples.
- Errors are a ratio, over requests you agreed to count.

## Further reading

- Google, *Site Reliability Engineering*, "The Four Golden Signals": <https://sre.google/sre-book/monitoring-distributed-systems/>
- Brendan Gregg, "The USE Method": <https://www.brendangregg.com/usemethod.html>
- Tom Wilkie, "The RED Method": <https://grafana.com/blog/2018/08/02/the-red-method-how-to-instrument-your-services/>
- Jeffrey Dean and Luiz André Barroso, "The Tail at Scale" (CACM, 2013): <https://research.google/pubs/the-tail-at-scale/>
