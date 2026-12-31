# Tight Box

Practice for *Hardened Compose*. `compose.yaml` runs one service, `resizer`, which makes small pictures. It needs its
port, the folder `/pictures` to **read** and a place for temporary files. It got much more. Fix the file:

| Finding | What the fixed file must say |
| --- | --- |
| it runs as root | `user: "10002:10002"` |
| it can write everywhere | `read_only: true`, with a `tmpfs` on `/tmp` |
| it can change the pictures | `./pictures` mounted at `/pictures`, **read-only** |
| it uses the network of the host | no `network_mode`; publish `127.0.0.1:9000:9000` instead |
| it has extra capabilities | `cap_drop: [ALL]`, and `cap_add` is gone |
| a program with setuid could win rights back | `no-new-privileges:true` in `security_opt` |
| a big picture can take the whole server | limits of `128M` memory and `50` processes (`deploy.resources.limits`, `pids`) |
| its logs grow forever | the driver `json-file` with `max-size: "5m"` and `max-file: "2"` |

The image stays `ghcr.io/dojo-example/resizer:2.1.0`.

The check runs `docker compose config`, starts nothing and reads the normalised result, so every valid spelling works. Try
it yourself: `docker compose config`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
