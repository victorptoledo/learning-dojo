# The Edge and the Plumbing: Proxies, Service Mesh, Log Pipelines and Artifacts

Some infrastructure is so common that it disappears from view until it breaks: the web server or
proxy every request passes through, the mesh that carries traffic between services, the pipeline
that carries logs, and the repository that holds what you deploy. This lesson covers each one, what
it does, and the mistakes that cause incidents.

## Web servers and proxies

| Kind | Sits | Does |
| --- | --- | --- |
| **Web server** | in front of files or an app | serves static files, terminates TLS, compresses (Nginx, Apache httpd, Caddy) |
| **Reverse proxy** | in front of your servers, for clients | TLS termination, routing by host and path, load balancing, caching, rate limits, hiding the backends (Nginx, HAProxy, Envoy, Traefik, cloud load balancers) |
| **Forward proxy** | in front of clients, for the internet | egress control, filtering, caching for an office or a cluster (Squid, corporate proxies, `HTTPS_PROXY`) |
| **API gateway** | a reverse proxy with API features | auth, keys, quotas, transformations (Kong, cloud gateways) |

A minimal Nginx reverse proxy:

```nginx
upstream orders {
    least_conn;
    server 10.1.0.11:8080 max_fails=3 fail_timeout=10s;
    server 10.1.0.12:8080 max_fails=3 fail_timeout=10s;
    keepalive 32;
}

proxy_cache_path /var/cache/nginx keys_zone=edge:50m max_size=2g inactive=1h;

server {
    listen 443 ssl;
    http2 on;
    server_name shop.example;
    ssl_certificate     /etc/ssl/shop.pem;
    ssl_certificate_key /etc/ssl/shop.key;

    location /static/ {
        proxy_cache edge;
        proxy_cache_valid 200 10m;
        add_header X-Cache $upstream_cache_status;
        proxy_pass http://orders;
    }
    location / {
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 30s;
        proxy_pass http://orders;
    }
}
```

What goes wrong at the edge:

- **Trusting forwarded headers.** `X-Forwarded-For` is a list each proxy appends to; a client
  can send a fake one. Only addresses added by **your** proxies are trustworthy: take the first
  untrusted address from the right (Nginx `real_ip_header` with `set_real_ip_from`, the
  `Forwarded` header of RFC 7239). Rate limits and audit logs keyed on a spoofed IP are useless.
- **Timeouts and retries** that do not match the backend's (a proxy that retries a POST, or
  times out before the app does).
- **Caching** what should not be cached: responses with cookies or `Authorization`, or without a
  correct `Vary`. Cache only what `Cache-Control` allows and show the cache status in a header and
  in logs.
- **Buffering and limits**: request body sizes, header sizes, WebSocket upgrades and streaming
  responses need explicit configuration.

**Caching layers** from the client inwards: the browser, a CDN at the edge, a reverse proxy
cache, the application cache (Redis or memory) and the database's own cache. Each layer needs a
rule for what it stores and how it is invalidated.

## Service mesh

A **service mesh** moves service-to-service networking out of the application and into the
platform: a proxy next to every service (the **sidecar**, usually Envoy) or a per-node proxy
(Istio's **ambient** mode with ztunnel, Cilium), all configured by a **control plane**.

What it gives you without changing code:

- **mTLS** between every pair of services, with identities (SPIFFE) and authorization policies
  ("only checkout may call payments").
- **Traffic management**: retries, timeouts, circuit breaking, canary splits by weight or header,
  fault injection for chaos tests.
- **Telemetry**: request metrics and traces for every hop, consistent across languages.

The costs: more moving parts, more memory and latency per hop (less with ambient or eBPF data
planes), and a new thing to upgrade and debug. Adopt a mesh for a concrete need (zero-trust mTLS,
uniform traffic policy across many teams), not by default. Istio and Linkerd are the common
choices; Consul and Cilium are others. In Kubernetes, the **Gateway API** is the standard way to
configure both ingress and mesh routing.

## Log pipelines

Logs move through the same stages whatever the tools:

```text
app writes ──▶ collect ──▶ parse and enrich ──▶ redact and filter ──▶ ship ──▶ store and index ──▶ query
 (stdout,       (Fluent Bit,  (fields from text,   (secrets, PII,       (buffer,   (Elasticsearch or   (Kibana,
  JSON lines)   Vector,        k8s metadata)         noisy debug)         retry)     OpenSearch, Loki,    Grafana)
                OTel Collector)                                                     ClickHouse)
```

- **Write structured logs** (JSON with stable field names) so parsing is not needed; when it is
  (proxies, legacy apps), parse once at the collector.
- **ELK / EFK**: Elasticsearch indexes every field, so search is powerful and storage is costly.
  **Loki** indexes only labels and stores compressed text, so it is cheap if labels stay few
  (service, environment, level), never request ids or user ids.
- **Redact before shipping**: tokens in query strings and personal data must not reach the store.
- **Retention and cost**: keep hot data briefly, archive to object storage, sample or drop debug
  noise, and alert on log volume.
- Correlate logs with traces by writing the **trace id** in every line (OpenTelemetry does this).

## Artifact repositories

Everything you deploy should come from an **artifact repository**, never from a laptop or a
rebuilt branch:

| Artifact | Repository |
| --- | --- |
| container images | a registry: Harbor, ECR, GCR/Artifact Registry, ACR, GHCR, Docker Hub |
| Maven, npm, PyPI, NuGet packages | Nexus, Artifactory, GitHub Packages, cloud artifact services |
| binaries and Helm charts | the same tools, or OCI registries for charts |

Practices that matter:

- **Build once, promote the same artifact** through environments by digest
  (`image@sha256:...`), never by rebuilding or re-tagging `latest`.
- **Immutable tags** for releases, and retention rules for snapshots.
- **Proxy and cache** public registries (pull-through caches) so builds survive outages and rate
  limits, and so you control what enters.
- **Sign and attest**: Cosign signatures, SBOMs and SLSA provenance, verified at deploy time.
- **Scan** artifacts for known vulnerabilities in the registry, not only in CI.

## Summary

- Proxies terminate TLS, route, balance and cache; trust forwarded headers only from your own
  proxies, and align timeouts, retries and caching rules with the backends.
- A service mesh gives mTLS, traffic policy and telemetry to every service, at a cost in
  complexity: adopt it for a concrete need.
- Log pipelines collect, parse, redact, ship and store; structure logs at the source, keep Loki
  labels few, and control retention.
- Deploy only artifacts from a repository, promoted by digest, signed and scanned.

## Further reading

- NGINX, "NGINX Reverse Proxy": <https://docs.nginx.com/nginx/admin-guide/web-server/reverse-proxy/>
- MDN, "X-Forwarded-For": <https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For>
- RFC 7239, "Forwarded HTTP Extension": <https://www.rfc-editor.org/rfc/rfc7239>
- Istio, "Ambient mode overview": <https://istio.io/latest/docs/ambient/overview/>
- Grafana Loki, "Label best practices": <https://grafana.com/docs/loki/latest/get-started/labels/bp-labels/>
- Fluent Bit documentation: <https://docs.fluentbit.io/>
- SLSA specification: <https://slsa.dev/spec/>
