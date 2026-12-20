---
from: go
status: draft
concept: "Running a Go service behind a proxy"
from_way: "http.ListenAndServe on a hard-coded port, flags for configuration."
native_way: "The same binary, configured from the environment, behind a reverse proxy, with http.Server.Shutdown on SIGTERM."
sensei_tip: "Read r.RemoteAddr, and X-Forwarded-For only if RemoteAddr is one of your proxies; httputil.ReverseProxy is itself a reverse proxy in a few lines."
---

| Go | Behind a proxy |
| --- | --- |
| `flag.Int("port", ...)` | `os.Getenv("PORT")` |
| `log.Fatal(http.ListenAndServe(...))` | `srv.Shutdown(ctx)` on `signal.NotifyContext` |
| `httputil.ReverseProxy` | nginx in front |
