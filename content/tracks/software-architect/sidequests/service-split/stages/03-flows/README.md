Add `flow(flow, availability) -> FlowReport(flow, latencyMs, hops, services, availability)`.
`Flow.java` and `FlowReport.java` are added for you. A `Flow(name, entry, steps)` is a user
request that enters at module `entry` and makes its steps one after the other; each
`Step(from, to, workMs)` costs `workMs` of work in the module called.

| Field | Value |
|---|---|
| `latencyMs` | the work of every step, plus a round trip of `2 * NETWORK_MS` (5 ms each way) for every step between two services |
| `hops` | how many steps cross services |
| `services` | the services the request needs (the entry's and every step's), sorted |
| `availability` | the product of those services' availabilities, from the map, rounded to 6 decimals (`Math.round(x * 1_000_000) / 1_000_000.0`) |

Every service needed must be in the map, or it is an `IllegalArgumentException`
`no availability for SERVICE`.

> [!TIP]
> Availabilities multiply because the request fails when **any** of its services is down: four
> services at 99.9% give 99.6%, about 35 hours of failures a year instead of 9.
