# Checkpoint 2: Intermediate

This checkpoint closes the **Intermediate** phase. It has two parts, and you need both:

1. **The quiz** (press **Q**): eight questions over the whole phase. You need 7 right.
2. **The integration kata** (press **Enter**): a worker takes orders from a queue. Give it recording
   rules, alerts that also catch a worker that does nothing, and the dashboard for whoever is on call.

Do them in any order. Before you start, review:

| Lesson | Ask yourself |
| --- | --- |
| Histograms | What does the quantile assume inside a bucket? Why must 0.3 be a bound? |
| Alerting | Which alert fires when there is no data? What does `equal` protect? |
| Alert routing (kata) | Where does an alert with no known label go? |
| Dashboards | Who reads this page, and what is its question? |
| Tracing | Where do traces break? When do you use a link in place of a parent? |
| Trace context (kata) | What must happen to the current span when the block raises? |

> [!TIP]
> If a quiz question surprises you, open its lesson again before you retry.
