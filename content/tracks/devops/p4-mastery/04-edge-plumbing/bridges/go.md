---
from: go
status: draft
concept: "Proxies, mesh, logs and artifacts"
from_way: "net/http serving TLS itself, log.Printf, binaries copied with scp."
native_way: "A proxy or mesh in front, slog JSON to stdout, binaries in images from a registry."
sensei_tip: "httputil.ReverseProxy is a full reverse proxy in a few lines; much of the cloud-native edge (Traefik, Caddy, parts of Istio) is written in Go."
---

| Go habit | Platform equivalent |
| --- | --- |
| `ListenAndServeTLS` | TLS at the edge proxy |
| `log.Printf` | `log/slog` JSON handler to stdout |
| `scp` a binary | image pushed to a registry, deployed by digest |
| custom retry loops | mesh retries and timeouts |
