# Front Door

Practice for the *Final Exam*. `radio.sh` plays one station and is right as it is. It reads its settings from
`/tmp/radio.conf`, which must be written at **every start** from the environment. Write that step, `entrypoint.sh`, and fix
`compose.yaml`; the `Dockerfile` is done.

**entrypoint.sh** (a `sh` script; `ENTRYPOINT ["entrypoint.sh"]` runs it with the `CMD` as arguments)

1. When `STATION` is empty or missing, print `entrypoint: STATION is required` on **stderr** and exit `64`.
2. `VOLUME_LEVEL` is `5` unless it is set.
3. Write `/tmp/radio.conf` with two lines: `station=...` and `volume=...`.
4. Hand over to the command it was given, whatever it is, **as the same process**: the radio must be process 1.

```text
docker run --rm radio                                ->  radio: pid 1 plays jazz at 5
docker run --rm radio cat /tmp/radio.conf            ->  station=jazz
                                                         volume=5
docker run --rm -e STATION= radio                    ->  entrypoint: STATION is required
```

**compose.yaml** (checked with `docker compose config`, not started): the service `radio` must

- run **2** replicas and publish no fixed port of the host (`ports: ["8000"]` lets Docker choose);
- replace one replica at a time, starting the new one first, and go back when it fails (`update_config` with `parallelism: 1`,
  `order: start-first`, `failure_action: rollback`);
- get 20 seconds to finish its song (`stop_grace_period`).

> [!TIP]
> `"$@"` as the last line runs the command as a **child**, and the shell stays process 1 and keeps the `SIGTERM` for itself.
> `exec "$@"` replaces the shell. `set -eu` stops at the first error; `${STATION:-}` is safe with it.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
