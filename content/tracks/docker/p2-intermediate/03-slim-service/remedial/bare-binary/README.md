# Bare Binary

Practice for *Slim Service*. `main.go` is a small command that turns a number into Roman numerals. The starter `Dockerfile`
works, and its image has about 300 MB, because it ships the compiler too. Rewrite it with two stages:

```text
docker run --rm roman 2026      ->  MMXXVI
```

| Rule | How it is checked |
| --- | --- |
| the first stage builds with `golang:1.27-alpine` | the Dockerfile |
| the last stage is `FROM scratch`: an empty image | the files, `/bin/sh` is absent |
| the image has only the program, `/roman`, and at most **10 MB** | the files, `Size` |
| it runs as the user `65534:65534` | `Config.User` |
| `/roman` is the exec-form `ENTRYPOINT` | `Config.Entrypoint`, the output |

An empty image has no C library, so the program must bring everything itself: build with `CGO_ENABLED=0`. It has no
`/etc/passwd` either, so a user name means nothing there: `USER` takes numbers.

Tools: `FROM ... AS build`, `RUN CGO_ENABLED=0 go build -ldflags="-s -w" -o /out/roman .`,
`COPY --from=build /out/roman /roman`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
