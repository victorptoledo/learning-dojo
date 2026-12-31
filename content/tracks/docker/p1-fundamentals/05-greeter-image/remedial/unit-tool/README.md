# Unit Tool

Practice for *Greeter Image*. `miles.sh` is written already: it turns kilometres into miles, with `DIGITS` decimals.
Package it so that the image is a command:

```text
docker run --rm miles                     ->  1 km = 0.6 mi
docker run --rm miles 42 100              ->  42 km = 26.1 mi
                                              100 km = 62.1 mi
docker run --rm -e DIGITS=3 miles 42      ->  42 km = 26.098 mi
```

| Rule | How it is checked |
| --- | --- |
| start from `alpine:3.24` and copy the whole folder with `COPY . .` into `/tool` | the Dockerfile, `Config.WorkingDir` |
| `ENTRYPOINT` is `/tool/miles.sh`, in exec form | `Config.Entrypoint` |
| without arguments it converts `1` | `Config.Cmd`, the output |
| `DIGITS` is `1` unless somebody changes it | `Config.Env` |
| `drafts/`, `tests/` and `*.md` never reach the image | the files of the image |

`miles.sh` has no execute permission in the folder, and Windows cannot give it one: set it while you copy, with
`COPY --chmod=755 miles.sh ./`, after the first copy.

> [!TIP]
> `docker run IMAGE a b` runs `ENTRYPOINT` followed by `a b`. Only without arguments does `CMD` take their place.
> `.dockerignore` stands next to the Dockerfile and has one pattern on each line, such as `drafts` or `*.md`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
