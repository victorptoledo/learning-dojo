# Debugging Production: Hypotheses, Comparisons and Timelines

You have metrics, logs, traces and profiles. Under pressure, many people use them the way one looks for keys:
opening the same drawers again, faster. A method is slower for five minutes, and quicker after that.

## First, stop the bleeding

If users are suffering and there is a safe way back (undo the release, turn off the flag, move traffic), take it
**before** you understand. Telemetry was recorded, so the evidence will still be there. Save what is not recorded, such as
a thread dump of the sick instance.

## 1. State the problem in numbers

"The site is slow" cannot be investigated. Fill in this sentence:

> Since **when**, **who** sees **what**, **how much**, compared with **what is normal**?

"Since 10:02, 4% of `POST /pay` take more than 5 s, compared with 0.1% normally. Other routes are fine." The last sentence
is worth as much as the first: knowing what is **not** broken rules out half of the causes.

## 2. Compare the bad with the good

Take the bad requests, take a baseline of good ones from the same period, and ask **what the bad have that the good do
not**. For each attribute, compare the shares:

| Attribute | Among bad | Among good | Difference |
| --- | --- | --- | --- |
| `provider = acme` | 98% | 21% | **+77** |
| `version = 41` | 52% | 50% | +2 |
| `region = sa-east-1` | 61% | 58% | +3 |

The answer jumps out: `acme`. The version, which everyone suspected, is innocent. Tools do this for all attributes at once,
and you build one in the next kata. It only works with **wide events**, which is why you collect context you do not need today.

Beware of three things:

- **A share without a baseline means nothing.** "90% of the errors are on Android" is no clue if 90% of the
  traffic is Android.
- **Small groups swing wildly.** Three out of three is not proof.
- **Attributes travel together.** All of version 41 may run in one region. If two stand out, look for cases where they
  differ.

## 3. Line things up in time

Most incidents follow a change. Put on one line: deployments, flags, configuration, migrations, scheduled jobs, traffic,
a provider's status, and the symptom.

```text
09:58  deploy search 212
10:00  nightly export starts (late today)
10:02  p99 of /pay rises                ← symptom
10:03  database connections at the limit
```

Find when the symptom **really** began, with short windows and the raw data. A 5 minute rate and a `for` of 5 minutes make the
alert ring up to ten minutes after the cause. A cause comes before its effect. Coming before is needed, and it is not
enough: `search 212` also came before.

## 4. Test hypotheses, one at a time

Write it with its prediction:

> *If* the export holds the connections, *then* the waiting time for a connection rises at 10:00, *and* it falls when we stop
> the export.

Choose the test that is **cheap and can prove you wrong**. Looking for what confirms you is easy, and it always finds something.
Change one thing at a time, write down what you did and when, and undo what did not help. Two changes at once teach
nothing.

After twenty minutes with no progress, say so aloud, and tell somebody what you know. Explaining it often finds the gap.

## Resources and saturation

When comparison and timeline give nothing, go down the stack with USE: for each resource under the slow part (CPU, memory, disk,
pools, locks, quotas), look at use, saturation and errors. Slow, with nothing busy, usually means a queue nobody measures.

A classic: retries. A dependency slows down, clients retry, load doubles, and it slows down further. The original
cause is long gone and the system stays down. Look for **traffic that grows after the symptom**.

## 5. Leave it better

The incident ends when the next one is easier. Ask: **which question took the longest to answer, and which field would have
answered it at once?** Add that field, that link, that panel, and delete the alert that did not help. Write the timeline while
you remember it. The postmortem itself, blameless, is in the DevOps track.

## Summary

- Mitigate first; the evidence is recorded.
- State it with when, who, what, how much and compared with what.
- Compare bad with good over all attributes, and mind baselines, small groups and correlated attributes.
- Line up changes and symptoms, and predict before you test.
- Finish by adding the field that you missed.

## Further reading

- Google, *Site Reliability Engineering*, "Effective Troubleshooting": <https://sre.google/sre-book/effective-troubleshooting/>
- *Debugging: The 9 Indispensable Rules*, David J. Agans (AMACOM, 2006)
- *Observability Engineering*, "Analyzing Events to Achieve Observability" (O'Reilly, 2022)
- Bronson and others, "Metastable Failures in Distributed Systems" (HotOS, 2021): <https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf>
