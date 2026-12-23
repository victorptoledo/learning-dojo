# Checkpoint 1: Fundamentals

This checkpoint closes the **Fundamentals** phase. It has two parts, and you need both:

1. **The quiz** (press **Q**): eight questions over the whole phase. You need 7 right.
2. **The integration kata** (press **Enter**): put telemetry around the request handlers of a shop,
   with metrics whose labels stay bounded, one wide event per request, and nothing secret in it.

Do them in any order. Before you start, review:

| Lesson | Ask yourself |
| --- | --- |
| The Prometheus model | How many series does this label create? Counter or gauge? |
| Metrics registry (kata) | What does a cumulative bucket count? What happens at the limit? |
| PromQL | Why does the rate come before the sum? Why did a route disappear from the ratio? |
| RED rules (kata) | How do you get 0 instead of nothing, and nothing instead of NaN? |
| Structured logging | What is constant in an event? Which fields will you slice by? What may never be there? |

> [!TIP]
> If a quiz question surprises you, open its lesson again before you retry.
