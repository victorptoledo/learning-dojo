# Heartbeat

Practice for *Checkpoint 1*. `beat.sh` is written already. It prints a line every `EVERY` seconds, and it keeps its last
number in the folder `STATE`:

```text
$ docker run --rm heartbeat
pid 1, every 2 s
beat 1: hello
beat 2: bonjour
```

The words come from `words.txt`, which hardly ever changes; `beat.sh` changes every week. Write the `Dockerfile`:

| Rule | How it is checked |
| --- | --- |
| start from `alpine:3.24` and work in `/app` | `Config.WorkingDir` |
| copy `words.txt` in a step of its own, **before** `beat.sh` | the history |
| set `EVERY=2` and `STATE=/state` | `Config.Env` |
| `/state` exists and is a **volume** | `Config.Volumes`, the files |
| the program is process **1**, started with an exec-form `CMD` as `sh beat.sh` | the logs, `Config.Cmd` |
| the container keeps running | its state |

Why the order? A build reuses a layer while its instruction and its files are the same, and builds every layer **after**
the first change again. What changes least goes first.

Try it: `docker build -t heartbeat .`, `docker run --rm --name hb heartbeat`, and `docker stop hb` in another terminal.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
