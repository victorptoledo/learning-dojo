# Mute Worker

Practice for *Broken Image*. `worker.sh` counts letters, writes its number to `/data/count` and logs to standard output. The
script is right and stays as it is. The image is wrong in **three** ways, and each fault hides the next one. Find them and fix
the `Dockerfile`.

```text
docker build -t worker .
docker run -d --name w worker
docker ps -a                 # the state and the exit code
docker logs w                # what it said
docker run --rm -it --entrypoint sh worker      # look around as the same user
docker rm -f w
```

What the fixed image must do:

| Expectation | How it is checked |
| --- | --- |
| the container keeps running | its state |
| `docker logs` shows `worker: ready` and `worker: 1 letters` | the logs |
| the worker is process 1, so that `docker stop` reaches it | the logs say `worker: pid 1` |
| it runs as the user `postman`, **not** as root | `Config.User`, the logs |
| `/data` is still a volume, and the worker can write there | `Config.Volumes`, the logs |

> [!TIP]
> Exit code 126 means "found, but not executable" and 127 "not found". A volume starts with the content **and the owner** that
> its folder has in the image. Output that goes to a file inside the container is not in `docker logs`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
