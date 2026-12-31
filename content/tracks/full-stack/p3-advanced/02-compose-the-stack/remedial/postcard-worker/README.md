# The Postcard Worker

Practice for *Compose the Whole Stack*. A web shop prints postcards. A visitor must not wait for the printing, so the web server puts a job into a queue, and a **worker** does it later. The `compose.yaml` that you get starts the web server and forgets the rest. Change it:

| Service | What the file must say |
| --- | --- |
| `web` | as it is: the image `ghcr.io/dojo-example/postcards:1.4.0`, the command `["node", "web.js"]` and the port `127.0.0.1:8080:8080` |
| `worker` | the **same image**, with the command `["node", "worker.js"]`. **Two** containers (`deploy: replicas`), and no ports at all: two containers cannot share one |
| `queue` | `valkey/valkey:9-alpine`, no ports. A health check with `["CMD", "valkey-cli", "ping"]` every 5 seconds. The command `["valkey-server", "--appendonly", "yes", "--maxmemory-policy", "noeviction"]`: a cache may forget things, but a queue may not |

- `web` and `worker` both have `QUEUE_URL: redis://queue:6379` and `NODE_ENV: production`. Write this **once**, with a YAML anchor or with `x-…`. The check counts how often `redis://` is in your file.
- Both wait until the queue is **healthy**.
- A stop sends a signal, and after 10 seconds Docker kills. A postcard takes up to 40 seconds: give the worker a `stop_grace_period` of `45s`. `web` does not need that.
- The queue keeps its data in the named volume `jobs`, at `/data`.
- All three restart `unless-stopped`.

The check runs `docker compose config` and reads the result. Nothing starts.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
