# Sidequest: URL shortener in production

A URL shortener is the classic first service: one write endpoint, one read endpoint, and
every link must still work after a restart. Here you take it all the way, from an empty
folder to manifests a cluster would accept, with a different tool at each stage:

1. **The service, in Go** (checked on `dojo-go`): the HTTP API, kept in a file that survives
   restarts and half-written lines, plus the `shortener` command that reads its settings from
   the environment and can probe its own health.
2. **Metrics, in Go** (checked on `dojo-go`): `GET /metrics` in the Prometheus format, so you
   can see it working before it ships.
3. **The image, with Docker** (checked on `dojo-docker`): a multi-stage build into a small
   image that runs as a numeric non-root user, keeps its data on a volume and reports its
   health. The dojo builds it on your engine, starts it and calls it.
4. **The deployment, on Kubernetes** (checked on `dojo-k8s`, with no cluster): a Deployment,
   a Service and a PersistentVolumeClaim, with probes, resources, a locked-down container and
   the right rollout strategy for a single writer.
5. **The front door, on Kubernetes** (checked on `dojo-k8s`): a Gateway and an HTTPRoute
   (Gateway API) with TLS, a default deny and one policy that lets only the gateway's proxies in.

How it is checked:

- Each stage runs the tests of every stage up to it, each on its own image: when you are on
  stage 5, the Go tests, the image tests and the manifest tests all run, and all must pass.
  Changing the service later must not break the image, and so on.
- The names in each stage (the Go API, the endpoints, the environment variables, the
  manifest names and labels) are the contract. How you write the code inside is yours. Use the
  Go standard library only: the image is built with no network.
- Run the service locally with `go run ./cmd/shortener`, then
  `curl -i -X POST localhost:8080/links -d '{"url":"https://example.com/a"}'`.

When you are done, `[A]` copies a review prompt: ask an AI what would break first with two
replicas, and what it would take to get there.
