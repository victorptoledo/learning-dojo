# Observability

Observability from the first metric to a production investigation, with Prometheus 3.13 LTS or newer and OpenTelemetry: signals and what to measure, instrumentation, PromQL, structured logs, histograms, alert routing, dashboards, distributed tracing, the Collector, sampling, telemetry cost, Prometheus at scale, eBPF and continuous profiling, SLOs in awkward cases and debugging from evidence. The DevOps track introduces the subject in two lessons; this one is the depth behind them.

- **Id:** `observability` · **Archetype:** `platform` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 28 nodes (16 lessons, 8 katas, 4 checkpoints), 7,800 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-devops`, `dojo-python` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/observability/`](../../content/tracks/observability/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | What telemetry is for, what to measure, and a first report from raw events | 2 | 1 | none |
| P1 Fundamentals | The Prometheus data model, instrumentation, PromQL and structured logs | 3 | 2 | 300 XP |
| P2 Intermediate | Histograms, alerts that reach the right person, dashboards and distributed tracing | 4 | 2 | 350 XP |
| P3 Advanced | OpenTelemetry Collector pipelines, sampling, and what telemetry costs | 3 | 2 | 400 XP |
| P4 Mastery | Prometheus at scale, profiling, SLOs in awkward cases and debugging from evidence | 4 | 1 | 450 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Log Reader |
| Yellow Belt | 300 | Metric Keeper |
| Green Belt | 1000 | Query Writer |
| Purple Belt | 2200 | Trace Follower |
| Brown Belt | 3800 | Pipeline Builder |
| Black Belt | 5800 | Observability Engineer |
| Sensei | 7400 | The One Who Asks Why |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | A lens for logs | 3 | `observability:P1` | dojo-python |
| N2 | The pager | 4 | `observability:P2` | dojo-python |
| N3 | Trace explorer (portfolio) | 4 | `observability:P3` | dojo-python |
| N4 | The error budget office | 5 | `observability:P4` | dojo-python |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D094** Observability is its own platform track; the two DevOps lessons stay as the introduction. Python katas build the mechanisms (registry, propagation, tail sampling), `dojo-devops` checks the configuration with promtool and amtool, and no kata needs a running backend.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
