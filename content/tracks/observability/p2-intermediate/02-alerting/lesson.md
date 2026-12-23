# Alerting: From a Rule to the Right Person

An alert interrupts a person. A good one arrives while something can still be done, reaches someone
who can do it, and says where to start. This lesson follows an alert from expression to phone. The
arithmetic of burn rates is in the DevOps track, and phase 4 builds on it.

## What deserves a page

| | Page | Ticket | Dashboard |
| --- | --- | --- | --- |
| When | users suffer now, or will within hours | it can wait for a working day | nobody needs to act |
| Example | 5% of payments fail | a certificate expires in 20 days | CPU at 85% |

Ask three questions: is it **urgent**, is it **actionable**, is it **real**? One "no" and it is not a
page. Alert on symptoms, since "payments fail" covers causes you have not imagined.

Some causes do deserve an alert, when they predict trouble with enough time to act: a disk that
will fill in four hours (`predict_linear`), a certificate, a full quota.

## Anatomy of a rule

```yaml
groups:
  - name: shop
    rules:
      - alert: ShopHighErrorRatio
        expr: job:http_errors_per_request:ratio_rate5m{job="shop"} > 0.05
        for: 5m
        keep_firing_for: 5m
        labels:
          severity: page
          team: payments
        annotations:
          summary: "{{ $value | humanizePercentage }} of shop requests are failing"
          runbook_url: https://runbooks.example.com/shop-errors
```

Every series the expression returns becomes an alert, with that series' labels plus the ones in
`labels`. It goes through states:

```text
inactive ──expr returns it──► pending ──`for` has passed──► firing ──expr is empty──► resolved
                                 └──expr is empty──► inactive
```

- `for` ignores short spikes. It also delays every page by that long.
- `keep_firing_for` keeps the alert firing for a while after the expression clears, so it does not
  flap between firing and resolved.
- **Labels identify** the alert, and changing one makes a different alert. Never put `$value` in a
  label: it would be a new alert at each evaluation. Values go in **annotations**.

## No data is not good news

If the metric vanishes, `ratio > 0.05` returns nothing, and an alert that returns nothing is
silent. The worst outage, with everything gone, looks perfectly healthy. Pair each important alert
with one of these:

```promql
up{job="shop"} == 0                                 # a target stopped answering
absent(up{job="shop"})                              # the whole job is gone
time() - batch_last_success_timestamp_seconds > 7200   # a job has not finished in 2 hours
```

And who alerts you when Prometheus is dead? A **dead man's switch**: an alert that always fires
(`expr: vector(1)`), sent to an external service that pages when it **stops** arriving.

## Alertmanager

Prometheus decides **what** is firing. **Alertmanager** decides **who** hears about it, how often, and
what to keep quiet. Its heart is a tree of routes:

```yaml
route:
  receiver: team-chat              # the default, when nothing below matches
  group_by: [alertname, cluster]
  group_wait: 30s                  # wait for companions before the first message
  group_interval: 5m               # wait before telling about new alerts in a group
  repeat_interval: 4h              # remind while it is still firing
  routes:
    - matchers: [severity="page"]
      receiver: on-call
      routes:
        - matchers: [team="payments"]
          receiver: payments-on-call
    - matchers: [severity="ticket"]
      receiver: tickets
```

An alert enters at the top, goes into the **first child that matches**, and continues down. The
deepest match gives the receiver. With `continue: true` it also tries the next siblings. Children
inherit the settings they do not change.

**Grouping** is what saves a night: when a database dies and 80 instances complain, you get one
message with 80 alerts and not 80 messages. Group by what is fixed together, and never by
`instance`.

**Inhibition** mutes alerts that another one explains:

```yaml
inhibit_rules:
  - source_matchers: [alertname="ClusterDown"]
    target_matchers: [severity=~"page|ticket"]
    equal: [cluster]
```

While `ClusterDown` fires, other alerts **of the same cluster** are quiet. Without `equal`, one broken
cluster would mute all the others.

**Silences** are temporary and made by a person: "mute this until 14:00, I am working on it". Always
give an end and a comment. **Time intervals** do it on a schedule, for example to hold tickets
outside working hours. Never use them on pages.

`amtool check-config` validates the file, and `amtool config routes test severity=page
team=payments` prints which receiver would get that alert. You will use both in the next kata.

## Keep it healthy

- Each page has a **runbook**: what it means, how to confirm it, first actions, who to call.
- Review pages every week. If nobody did anything, delete it, demote it or fix the threshold.
- Test the way to the phone with a real alert, at least after every change of configuration.
- Tools change: Opsgenie, for years a common receiver, closes in April 2027. The routing tree
  survives a change like that when receivers have role names, such as `on-call`.

## Summary

- Page for urgent, actionable, real symptoms. Everything else is a ticket or a graph.
- `for` filters spikes, `keep_firing_for` stops flapping, values go in annotations.
- Alert on missing data, and watch the watcher with a dead man's switch.
- Alertmanager groups, routes to the deepest match, inhibits with `equal`, and silences with an end.

## Further reading

- Prometheus, "Alerting" best practices: <https://prometheus.io/docs/practices/alerting/>
- Prometheus, "Alertmanager configuration": <https://prometheus.io/docs/alerting/latest/configuration/>
- Google, *The Site Reliability Workbook*, "Alerting on SLOs": <https://sre.google/workbook/alerting-on-slos/>
- Google, *Site Reliability Engineering*, "Practical Alerting": <https://sre.google/sre-book/practical-alerting/>
