Write the configuration and readiness of the service, the first things a platform asks of it.

**`loadConfig(spec, env)`** reads each key of `spec` from `env`. An empty value counts as
missing; a missing value uses the field's `default` (parsed like a given one); a missing
**required** value is a problem. Types: `string` as is; `int` digits with an optional `-`;
`bool` `true`, `false`, `1` or `0` in any case; `url` one `new URL` accepts with `http:` or
`https:`. Keys in `env` that the spec does not name are ignored.

Do not stop at the first problem: check every key (sorted) and, if any failed, throw a
`ConfigError` whose `problems` are `KEY: missing`, `KEY: not an integer: <raw>`, `KEY: not a
boolean: <raw>` or `KEY: not a URL: <raw>`. Otherwise return the values set.

**`describeConfig(spec, config)`**: `KEY=value` lines, sorted, with `***` for secret fields. This
is the line you log at startup.

**`checkReadiness(checks, timeoutMs)`** runs every check **at the same time**, each with its own
timeout, and returns `{ ready, checks }`: per name `ok`, `timeout` or `failed: <message>`; ready
only when all are `ok`.

> [!NOTE]
> Liveness ("restart me") and readiness ("do not send me traffic yet") are different questions.
> A readiness check that hangs is as bad as one that fails, hence the timeout.
