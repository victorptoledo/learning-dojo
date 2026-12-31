# On Every Machine

Practice for *Collector Gateway*. The gateway is in one place. But the programs should not send their data over the network themselves. So a small collector, the **agent**, runs on each machine: it is near, it never makes a program wait, and it knows which machine this is. Complete `agent.yaml`.

**Receivers**

1. `otlp` for the programs on this machine **only**: both protocols listen at `127.0.0.1`, not at `0.0.0.0`. (The ports stay.)
2. `hostmetrics` measures the machine itself every `30s`, with the scrapers `cpu`, `memory` and `filesystem`.

**Processors**

3. `memory_limiter` comes first in every pipeline, with a `check_interval` and a limit.
4. `resourcedetection` adds the name of the machine, with the detectors `env` and `system`. What a program says about itself must win: `override: false`. It is in **every** pipeline.
5. A `filter` processor drops logs below INFO: `log.severity_number < SEVERITY_NUMBER_INFO`. Only the pipeline for logs has it. Throw things away as early as you can.
6. No sampling here. The spans of one trace come from many machines, so an agent sees only a part of it. The gateway decides.

**Exporter** `otlp_http/gateway`

7. When the gateway is away, keep data in a `sending_queue` with a `queue_size` of 1000, and stop trying after `5m`. An agent has only little memory, and old data is worth less than a machine that runs.

**Pipelines**: `traces` and `logs` from `otlp`, and `metrics` from `otlp` and `hostmetrics`. All go to the gateway. Every component that is defined must also be used.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
