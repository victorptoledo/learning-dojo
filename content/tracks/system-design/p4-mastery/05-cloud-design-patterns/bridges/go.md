---
from: go
status: draft
concept: "Cloud design patterns"
from_way: "Go services that proxy files with io.Copy and run long work in the handler goroutine."
native_way: "Named patterns at the system level: gateways and sidecars, pre-signed URLs, queued workers behind 202 responses, and a checklist of performance antipatterns."
sensei_tip: "Many sidecars and gateways (Envoy's Go control planes, Traefik, Caddy) are written in Go; the s3.PresignClient of aws-sdk-go-v2 is the valet key."
---

| Go | Cloud pattern |
| --- | --- |
| `httputil.ReverseProxy` | gateway routing |
| `s3.NewPresignClient(client).PresignPutObject(...)` | valet key |
| `w.WriteHeader(http.StatusAccepted)` with a job URL | asynchronous request-reply |
| goroutine worker pools reading from a queue | competing consumers |
| channels between stages | pipes and filters (within one process) |
| one shared `http.Client` with a tuned `Transport` | avoiding improper instantiation |
