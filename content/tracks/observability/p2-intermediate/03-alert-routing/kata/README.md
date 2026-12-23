# Alert Routing

Complete `alertmanager.yml`. The receivers are given; do not rename them. Alerts have the labels
`alertname`, `cluster`, `service`, `severity` (`page` or `ticket`) and `team`.

**Routes**

| Alert | Receivers |
| --- | --- |
| `alertname="Watchdog"`, the dead man's switch, whatever its other labels | `heartbeat` |
| a page of the team `payments` | `payments-on-call` **and** `payments-chat` |
| any other page | `on-call` |
| a ticket | `tickets` |
| anything else | `team-chat` |

**Grouping and timing**

- By default, group by `alertname` and `cluster`: wait 30 s for the first message, 5 minutes between
  updates, and repeat after 4 hours.
- Pages wait only 10 s, and repeat after 1 hour.
- Tickets group by `alertname` and `team`.
- The heartbeat goes out at once (`0s`), and repeats every minute. The external service pages if it
  misses a few, so its `group_interval` must be 1 minute as well.

**Inhibition**

- While `ClusterDown` fires, pages and tickets **of the same cluster** are quiet. `ClusterDown` itself
  must still go out.
- A page mutes the tickets of the same `service` in the same `cluster`.

**Working hours**

- Tickets are only sent from Monday to Friday, 09:00 to 18:00, in `America/Sao_Paulo`. Call the
  interval `working-hours`. Pages are never held.

The dojo runs `amtool check-config`, tests the tree with `amtool config routes test`, and reads the
rest of the file. With amtool installed you can try a route yourself:

```bash
amtool config routes test --config.file=alertmanager.yml severity=page team=payments
```
