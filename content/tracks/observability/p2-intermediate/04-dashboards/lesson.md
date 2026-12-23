# Dashboards: One Question per Page

Every company has the dashboard with sixty graphs that nobody opens. It grew one panel at a time,
one per incident, and it now answers no question at all. A useful dashboard is closer to a
page of a book: it has a subject, a reader and an order.

## Start with the reader

Write one sentence before you draw anything: **"This page tells [who] whether [what]."**

| Dashboard | Reader | Question |
| --- | --- | --- |
| Shop overview | whoever is on call | are customers fine right now? |
| Shop: one service | whoever is investigating | which part of it is unwell? |
| Capacity | the team, each month | when do we run out? |
| Release | whoever deploys | is the new version worse than the old one? |

If a panel does not help to answer that sentence, it belongs somewhere else.

## Layout: symptom first

People read from the top left. Use that:

1. **Top row: is it fine?** The objective and the budget left, error ratio, p99, traffic. Big, with
   thresholds.
2. **Middle: where?** The same signals split by route, region or version.
3. **Bottom: why?** Dependencies, then resources: pools, queues, CPU.

One screen, without scrolling, for the first two. Details go in a second dashboard, one click away, with
the service and time range kept in the link.

Use the same order for every service. On call, someone who has never seen your service should
know where to look.

## Panels that do not lie

- **Units.** Set the unit on every axis: seconds, bytes, requests per second, percent from 0 to 1. A
  graph labelled `0.25` with no unit is a riddle.
- **Start error and traffic axes at zero.** A cut axis turns a change of 1% into a cliff.
- **Show the objective as a line.** "Is 420 ms bad?" should not need memory.
- **A few series per graph.** Beyond ten lines nobody can tell them apart. Use `topk` or a table.
- **Titles that ask or say something.** "Share of payments that failed", not `http_errors`.
- **Avoid gauges and pies for trends.** They show now and hide the way here.
- **No red and green alone.** About one man in twelve cannot tell them apart.

| You want to show | Panel |
| --- | --- |
| a value over time | time series |
| one number that matters now | stat, with a small trend |
| a latency distribution over time | heatmap |
| many things ranked | table or bar gauge |
| when something was in a state | state timeline |

A **heatmap** of a histogram shows what a p99 line cannot: two groups of requests, one at 50 ms and
one at 2 s, which usually means a cache hit and a miss.

## Queries in dashboards

- Use `$__rate_interval` in Grafana instead of a fixed range. It follows the zoom and never goes
  below four scrape intervals.
- Read expensive things from **recording rules**. A dashboard on a wall refreshes all day.
- **Variables** (`$service`, `$region`) turn one dashboard into forty. A variable with thousands of
  values, or a default of "All", can hurt the server.
- **Annotations** mark deployments and incidents as vertical lines. "It started at the deploy" is
  the most common finding there is, and this makes it visible.

## Dashboards as code

A dashboard edited by hand in the browser has no history, no review, and dies with its server. Keep
its JSON in Git and let Grafana load it (provisioning, Terraform or the operator). Generate it
from a library, such as Grafana's Foundation SDK or Jsonnet, when twenty services share one layout.

In the JSON, each panel has a `type`, a `title`, a `gridPos` (`x`, `y`, `w`, `h` on a grid 24
columns wide), `targets` with one `expr` each, and `fieldConfig.defaults` with the `unit` and
`thresholds`. The `uid` of the dashboard is part of its address, so set it yourself and links
will not break.

Then **delete**. If nobody has opened a dashboard in three months, archive it. Fewer, trusted pages
beat many doubtful ones.

## Summary

- One page, one reader, one question, written down.
- Symptoms on top, then where, then why, in the same order everywhere.
- Units, zero-based axes, objective lines and few series.
- JSON in Git, a fixed `uid`, recording rules for heavy queries, deploys as annotations.

## Further reading

- Grafana, "Dashboard best practices": <https://grafana.com/docs/grafana/latest/visualizations/dashboards/build-dashboards/best-practices/>
- Grafana, "Dashboard JSON model": <https://grafana.com/docs/grafana/latest/visualizations/dashboards/build-dashboards/view-dashboard-json-model/>
- Google, *The Site Reliability Workbook*, "Monitoring": <https://sre.google/workbook/monitoring/>
- *The Visual Display of Quantitative Information*, Edward Tufte (Graphics Press, 2001)
