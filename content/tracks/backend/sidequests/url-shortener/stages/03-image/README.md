Write a `Dockerfile` (and a `.dockerignore`) at the top of the folder. The dojo builds it on
your Docker engine **with no network**, so the only base images are the ones the Docker track
already uses: `golang:1.27-alpine` to build, and `alpine:3.24` or `scratch` to run. It then
starts one container with no network, no capabilities and 256 MB, and calls it from inside.

| Rule | Why |
|---|---|
| at least two stages; the final image has the binary, not the Go toolchain, the sources, the tests or the manifests | a small image with nothing to exploit |
| at most 20 MB | a static binary (`CGO_ENABLED=0`) on `scratch` is a few MB |
| runs as a numeric user that is not root (`USER 10001:10001`) | Kubernetes can check `runAsNonRoot` only on a numeric user |
| `ENV PORT=8080` and `ENV DATA_FILE=/data/links.jsonl`, `EXPOSE 8080` | the settings of stage 1, visible in the image |
| `VOLUME /data`, and `/data` writable by that user | the links outlive the container; on `scratch` there is no `mkdir`, so make the folder in the build stage and `COPY --chown` it |
| `HEALTHCHECK` in exec form running `shortener -healthcheck` | there is no shell, `curl` or `wget` to probe with |
| `ENTRYPOINT` or `CMD` in exec form | the binary is PID 1 and gets the signals |

The tests read the image configuration and its file list, wait for the container to become
healthy, then create a link with `POST /links` and follow it. `hadolint` checks the
`Dockerfile` too.

> [!TIP]
> Build the command, not the package: `go build -o /out/shortener ./cmd/shortener`. Try it
> with `docker build -t shortener .` and
> `docker run --rm -p 8080:8080 -v links:/data shortener`.
