# Continuous Profiling and eBPF: Down to the Line

The trace says that 800 ms went into `render invoice`, with no child spans. The metric says that the CPU is at
90%. Neither says **which code**. A profile does.

## How a sampling profiler works

About a hundred times per second, per CPU, the profiler interrupts the program and writes down the
**stack**: which function is running, who called it, and so on. After thirty seconds it counts them. A
function that shows up in 40% of the stacks used about 40% of the CPU. Because it samples and does not measure
each call, it costs around 1%, low enough for production.

The most common rates are odd numbers such as 99 or 19 per second, so that the profiler does not beat in
time with something that runs exactly every 10 ms.

## Reading a flame graph

```text
┌──────────────────────────── main ────────────────────────────┐
├──────────────── handle_invoice ───────────────┬── gc ────────┤
├──────── render ─────────┬──── load ───────────┤              │
├── regex_compile ──┬─esc─┤                     │              │
```

- **Width is the share of samples.** It is the only thing that matters.
- **Up or down is the call depth.** In this drawing, callers are above. Many tools turn it the other way.
- **The horizontal order is not time.** It is alphabetical, so that equal stacks merge.
- Look for **wide leaves**: functions that are wide where the stack ends. That is where the CPU really is.
  `main` is always 100% wide, and that means nothing.

Here `regex_compile` is the widest leaf. Somebody compiles the same expression for each invoice.

A **differential** flame graph compares two profiles and colours what grew and what shrank. "What does the
new version do that the old one did not?" becomes a picture.

## Kinds of profile

| Symptom | Profile |
| --- | --- |
| CPU is high | CPU |
| memory grows | heap in use |
| garbage collection is busy | allocations: who creates the garbage |
| slow with low CPU | off-CPU, wall-clock, lock or block |

The last line is the one people miss. A CPU profile of a waiting program is nearly empty.

## Continuous

A profile taken **after** the incident shows a healthy process. **Continuous profiling** collects a little from
each process all the time and stores it with labels and time, so you can ask for "checkout, 10:02 to 10:07,
version 41" the next day. Grafana Pyroscope and Parca are open source, and most vendors have one.

What you gain, apart from incidents: the list of the most expensive functions of the whole company. A 2%
function on 500 machines is ten machines.

In OpenTelemetry, **profiles** entered public alpha in March 2026. The Collector and an eBPF profiler support
them, and the format links a profile to a trace ID. Try it, but the project itself says not to rely on it for
critical production work yet.

## eBPF

**eBPF** runs small, verified programs **inside the Linux kernel**, attached to events: a system call, a
network packet, a timer, a function in a process. The kernel checks that they end and that they do not touch
memory they should not.

For observability, it means seeing without changing the application:

- **profiling** of every process on the machine, in any language that has readable stacks;
- **network** maps: who talks to whom, retransmissions, DNS latency;
- **RED metrics and basic spans** for HTTP, gRPC and SQL, by watching the calls that read and write
  (OpenTelemetry's eBPF instrumentation does this);
- one-off questions with `bpftrace`: "which files does this process open?"

| eBPF is good at | eBPF is poor at |
| --- | --- |
| covering everything at once, old binaries included | business context: it does not know the order or the customer |
| what happens in the kernel: disk, network, scheduler | following a request across threads and async code |
| low and predictable overhead | serverless and platforms where you do not control the kernel |

Use it as the **floor**: everything has basic signals from day one. Then add SDKs where the questions are about
your business.

**Risks.** An eBPF agent needs high privileges on the host and can read data from any process, including
what travels in clear text before encryption. Treat it as part of the security perimeter: known source, few
permissions, quick updates.

## Practical trouble

- **Missing symbols.** Stripped binaries show addresses and not names. Keep the debug symbols, and give them to
  the profiler.
- **Broken stacks.** Code compiled without frame pointers cuts the stack. Many distributions and Go keep them;
  other binaries need unwinding with DWARF data.
- **Interpreters.** Without support for the runtime you will see `_PyEval_EvalFrameDefault` and not your
  Python function.

## Summary

- A sampling profiler counts stacks: width is cost, and wide leaves are the work.
- Match the profile to the symptom; waiting does not show in a CPU profile.
- Keep profiles all the time, to compare before and after.
- eBPF covers everything without code, sees no business context and needs trust.

## Further reading

- Brendan Gregg, "Flame Graphs": <https://www.brendangregg.com/flamegraphs.html>
- eBPF, "What is eBPF?": <https://ebpf.io/what-is-ebpf/>
- OpenTelemetry, "Profiles": <https://opentelemetry.io/docs/concepts/signals/profiles/>
- *BPF Performance Tools*, Brendan Gregg (Addison-Wesley, 2019)
- "Google-Wide Profiling" (IEEE Micro, 2010): <https://research.google/pubs/google-wide-profiling-a-continuous-profiling-infrastructure-for-data-centers/>
