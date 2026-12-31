# Ready Check

Practice for *Checkpoint 2*. `bakery.sh` heats an oven for two seconds and then bakes. While the oven is hot, the file
`/tmp/hot` exists. A waiter must not start before that.

**Dockerfile**

| Rule | How it is checked |
| --- | --- |
| start from `alpine:3.24`; the script is `/app/bakery.sh`, started with `CMD ["sh", "/app/bakery.sh"]` | `Config.Cmd` |
| create the user `baker` with the number `10001` and run as it | `Config.User` is `baker` or `10001` |
| an exec-form `HEALTHCHECK` every **2 seconds** that runs `test -f /tmp/hot` | `Config.Healthcheck` |
| the container becomes `healthy` | its state |

**compose.yaml** (checked with `docker compose config`, not started)

| Rule |
| --- |
| a service `bakery`, built from this folder, that restarts `unless-stopped` |
| a service `waiter` with the image `alpine:3.24` and the command `echo "table for two"`, which starts only when `bakery` is **healthy** |
| `bakery` keeps its bread in the named volume `bread`, at `/bread` |

`RUN adduser -D -u 10001 baker` creates a user in Alpine.

> [!TIP]
> `depends_on: [bakery]` waits only until the container was **started**. The long form waits longer:
> `depends_on: { bakery: { condition: service_healthy } }`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
