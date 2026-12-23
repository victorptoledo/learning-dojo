# Why Observability: Questions Before Tools

At 10:07 a customer writes: "paying takes forever". The servers are up, the CPU is calm and every
health check is green. What do you look at? A team with good telemetry answers in minutes. A team
without it adds log lines, deploys and waits for the problem to come back.

**Telemetry** is the data a running system emits about itself. **Observability** is a property of
the system: how well you can explain what it is doing from that data alone, without shipping new
code to find out.

## Monitoring and observability

| | Monitoring | Observability |
| --- | --- | --- |
| Asks | questions you wrote down in advance | questions you have only now |
| Example | "is the disk above 90%?" | "why are payments slow for one bank since 10:00?" |
| Output | a check, a threshold, an alert | an explanation |
| Needs | a few well-chosen numbers | detail you can slice in ways nobody planned |

You need both. Monitoring tells you **that** something is wrong; observability lets you find out
**why**. Buying a tool gives you neither: a system that does not record which bank handled a
payment cannot answer a question about banks, whatever sits on top of it.

## Four signals

| Signal | What it is | Best question | What makes it expensive |
| --- | --- | --- | --- |
| **Metrics** | numbers aggregated over time, split by a few labels | "how much, how often, since when?" | the number of label combinations |
| **Logs** | records of single events | "what exactly happened here?" | volume in bytes |
| **Traces** | the timed steps of one request across services | "where did the time go?" | the number of requests recorded |
| **Profiles** | which code used the CPU or memory | "which function is burning it?" | how often you sample, and symbols |

The first three have been stable in **OpenTelemetry**, the vendor-neutral standard for producing
telemetry, for years. Profiles joined as a fourth signal and are still in alpha in 2026.

A metric is cheap because it forgets: a million requests become one counter. That is also its
limit, since it cannot tell you about request 734,112. A log or a trace remembers that request,
and you pay for remembering.

## One incident, four signals

1. **A metric raises the question.** The 99th percentile of `POST /pay` went from 0.4 s to 6 s at
   10:02. Traffic is normal and errors are low, so it is slowness and not an overload.
2. **A trace says where.** In a slow request, 5.6 of the 6 seconds are one span: the call to the
   bank gateway `acme`. The database and the cart are fast.
3. **A log says what.** The lines with that trace ID show `timeout after 2s, retrying` three times.
4. **A profile would not help here:** the process is waiting and not computing. If the CPU had been
   at 100%, it would have been the first place to look.

Each step narrowed the question for the next one. The links between them were built earlier: the
same service names everywhere, and a trace ID on every log line.

## Telemetry is a product decision

Recording everything is not the goal. Each piece of telemetry should earn its place:

- **Start from questions.** "Can customers pay?" comes before "what does this library export?".
- **Put context on events.** Which customer tier, which version, which region, which provider.
  Those fields are what you will slice by at 3 a.m.
- **Plan for the reader.** Someone tired who did not write the code will read it.
- **Know the bill.** Telemetry can cost as much as the system it watches. Phase 3 is about that.

> [!WARNING]
> Telemetry leaves your service and is read by many people. Passwords, tokens, card numbers and
> personal data do not belong in it, in any signal.

## Summary

- Monitoring watches for known problems; observability explains unknown ones.
- Metrics say how much and since when, traces say where, logs say what, profiles say which code.
- Moving between signals needs shared names and a trace ID, which must exist before the incident.
- Start from the questions users make you ask, not from what a tool collects by default.

## Further reading

- OpenTelemetry, "Observability primer": <https://opentelemetry.io/docs/concepts/observability-primer/>
- OpenTelemetry, "Signals": <https://opentelemetry.io/docs/concepts/signals/>
- Google, *Site Reliability Engineering*, "Monitoring Distributed Systems": <https://sre.google/sre-book/monitoring-distributed-systems/>
- *Observability Engineering*, Charity Majors, Liz Fong-Jones and George Miranda (O'Reilly, 2022)
