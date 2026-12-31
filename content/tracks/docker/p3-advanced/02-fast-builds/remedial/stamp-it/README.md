# Stamp It

Practice for *Fast Builds*. `main.go` prints its version, and the starter image always says `dev`. Improve its two-stage
`Dockerfile`:

| Rule | How it is checked |
| --- | --- |
| `docker run --rm stamp` prints `stamp 2.5.0` | the output |
| the label `org.opencontainers.image.version` is `2.5.0` too | `Config.Labels` |
| `2.5.0` stands **once** in the Dockerfile, in an `ARG VERSION=2.5.0` before the first `FROM` | the Dockerfile |
| `go build` runs with a cache mount on `/root/.cache/go-build` | the Dockerfile |
| `go.mod` is copied in a step of its own before `main.go` | the Dockerfile |

- An `ARG` before the first `FROM` belongs to no stage. Each stage that needs it repeats `ARG VERSION`, without a value.
- `go build -ldflags="-X main.version=${VERSION}"` sets the variable `version` of `main.go` while it links.
- `RUN --mount=type=cache,target=/root/.cache/go-build go build ...` keeps the folder between builds, and never puts it
  in a layer.

Try it: build with `--build-arg VERSION=9.9.9`, run the image, and look at the label with `docker image inspect`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
