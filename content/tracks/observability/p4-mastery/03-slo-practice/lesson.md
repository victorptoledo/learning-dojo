# SLOs in Awkward Cases: Low Traffic, Pipelines and Dependencies

The DevOps track teaches the core: an SLI is good events over valid events, the budget is `1 - SLO`, and
alerts watch how fast it burns, over two windows. That works beautifully for a service with a thousand
requests per second. This lesson is about everything else.

A one-minute refresher:

```text
objective 99.9% over 30 days → budget 0.1% of the requests
burn rate = error ratio / budget
burn rate 14.4 for 1 hour spends 14.4 / 720 = 2% of the month
```

## Few requests

A service with 200 requests a day and an objective of 99.9% may fail 6 times **a month**. One failure at night, when
it is the only request of the hour, is an error ratio of 100% and a burn rate of 1000. The page is
absurd.

Options, which can be combined:

- **Require a minimum of events** in the alert: `and sum(increase(requests_total[1h])) > 50`. Simple. It is also
  blind when a total outage stops the requests, so pair it with a probe.
- **Add synthetic requests.** A probe each minute makes 1,440 events a day. It covers the paths you thought of, and
  not the customer's strange case.
- **Lengthen the windows**: judge over days and open a ticket.
- **Join services** that fail together, or that serve the same journey, under one objective.
- **Lower the target.** With so few requests, call a person about each failure, or accept 99%.

## Requests or windows

| | Request-based | Window-based |
| --- | --- | --- |
| SLI | good requests / valid requests | good minutes / all minutes |
| A "good" unit | one request that worked | a minute in which 99% worked |
| An outage at 3 a.m. with 10 requests | hardly costs anything | costs as much as at noon |
| Fits | what users feel in total | contracts, low traffic, "is it up?" |

Request-based is the better default, because the budget is spent where users are. Say which one you use: the same
month can give 99.95% in one and 99.2% in the other.

## Latency

"The p99 is below 300 ms" cannot be added over time. Write it as events instead: **"99% of requests finish in
under 300 ms"**. Then the SLI is a bucket ratio, and budgets and burn rates work as before.

Use two thresholds to describe both the usual case and the tail: 90% under 100 ms **and** 99% under 1 s. And decide
what a slow failure is. Usually a request must be **both** successful and fast to be good.

## Jobs, queues and pipelines

Here there are no requests. Users care about something else:

| Kind | SLI |
| --- | --- |
| **Freshness** | share of time in which the data is younger than 15 minutes |
| **Correctness** | share of records that pass the checks |
| **Coverage** | share of the expected records that were processed |
| **On time** | share of days on which the report was ready by 7:00 |

Measure from the **outcome**. "The job exited with 0" is not an SLI: it may have processed no rows.

## Dependencies

If your service needs three others for each request, and each is at 99.9%, then the best you can offer is about
`0.999 × 0.999 × 0.999 = 99.7%`, before your own bugs. You cannot promise more than that, unless you
change the design: a cache, a default answer, a queue, a retry.

- **Hard dependency:** without it you fail. It limits your objective.
- **Soft dependency:** without it you degrade. The page loads without recommendations.

Turning hard into soft is the cheapest reliability there is. And count failures caused by others **in your
own** SLI, since the user does not care whose fault it was. Record the cause as well, so that the
conversation with the other team has numbers.

Users do journeys, not requests. "Buy a ticket" takes six calls over four services. One objective for the journey says
more than twenty for the endpoints.

## Choosing the number

1. Look at what the system does today, over three months.
2. Ask what users notice. Support tickets and lost sales, set beside the SLI, show where it starts to hurt.
3. Start a little below today's level, and review after a quarter.

An objective is wrong when nobody would change a decision because of it. If users complain while you are inside it, it
is too loose, or it measures the wrong thing. If it is broken each month and nobody cares, it is too tight.

## A policy people follow

Written before it is needed, one page, signed by product and engineering:

- **More than half the budget left:** release as you like, run experiments.
- **Less than a quarter:** risky changes need a second look.
- **Spent:** only fixes and reliability work until it recovers. *Name* who can grant an exception, and
  write each one down.
- **One incident took more than 20%:** a postmortem, with at least one action that gets done.

If the exception is granted every time, you do not have a policy. Change it or the objective.

## Summary

- With few events, use minimum counts, probes, longer windows, joined services or a lower target.
- Say whether you count requests or windows. Write latency as a share under a threshold.
- For data, measure freshness, correctness and coverage, from the outcome.
- Hard dependencies limit you; make them soft. Objectives and policies exist to change decisions.

## Further reading

- Google, *The Site Reliability Workbook*, "Implementing SLOs": <https://sre.google/workbook/implementing-slos/>
- Google, *The Site Reliability Workbook*, "Alerting on SLOs", low-traffic section: <https://sre.google/workbook/alerting-on-slos/>
- "The Calculus of Service Availability" (ACM Queue, 2017): <https://queue.acm.org/detail.cfm?id=3096459>
- *Implementing Service Level Objectives*, Alex Hidalgo (O'Reilly, 2020)
