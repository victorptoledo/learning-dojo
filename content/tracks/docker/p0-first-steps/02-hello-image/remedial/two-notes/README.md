# Two Notes

Practice for *Hello, Image*. The folder `notes/` has `monday.txt` and `friday.txt`. Write a `Dockerfile` that packages
both and prints Monday's note:

```text
docker build -t notes .
docker run --rm notes                       ->  the content of monday.txt
docker run --rm notes cat friday.txt        ->  the content of friday.txt
```

| Rule | How it is checked |
| --- | --- |
| start from `alpine:3.24` | the files of the image |
| both files are in `/notes`, which is also the working directory | the files, `Config.WorkingDir` |
| the label `org.opencontainers.image.description` says `Notes for the week` | `Config.Labels` |
| an **exec-form** `CMD` prints `monday.txt` | the output, `Config.Cmd` |

Instructions: `FROM`, `LABEL key="a value with spaces"`, `WORKDIR`, `COPY notes/ ./`, `CMD ["cat", "..."]`.

Why does the second command work? What you write after the image name replaces the whole `CMD`, and it runs in the same
working directory.

The dojo builds your image without a network, runs it as above and also checks the file with hadolint.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
