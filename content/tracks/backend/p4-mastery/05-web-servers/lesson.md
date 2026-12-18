# Web Servers, Reverse Proxies and the Twelve-Factor App

Your code does not answer the internet alone. Between the client and your handler there
is usually a CDN, a load balancer, a reverse proxy and an application server, and around it
a platform that starts, configures and stops it. This lesson covers those layers and the
**twelve-factor** rules that make a service easy to run on any of them.

## Application servers and web servers

- An **application server** runs your code and speaks HTTP: Tomcat, Jetty or Undertow
  embedded in Spring Boot, Netty under WebFlux, Kestrel in .NET, Gunicorn or Uvicorn in
  Python, Node's `http` module. It manages connections, threads (or an event loop, or
  virtual threads) and request parsing.
- A **web server** such as **nginx**, **Apache httpd** or **Caddy** serves static files
  very efficiently and, above all, acts as a **reverse proxy** in front of application
  servers. Caddy and Traefik add automatic TLS certificates; Envoy is the proxy inside most
  service meshes.

## What a reverse proxy does

A reverse proxy accepts the client's connection and forwards the request to a backend:

| Job | Why |
| --- | --- |
| TLS termination | certificates and ciphers in one place, HTTP/2 and HTTP/3 to clients |
| load balancing | round robin, least connections, consistent hashing across instances, with health checks |
| routing | `/api` to one service, `/` to static files, by host or path |
| buffering | slow clients do not hold application threads |
| compression and caching | gzip or Brotli, cache static and cacheable responses |
| limits | body size, timeouts, rate limits, connection limits |
| security headers | HSTS, CSP, hiding server versions |

```nginx
upstream app { server 10.0.1.11:8080; server 10.0.1.12:8080; keepalive 32; }
server {
    listen 443 ssl;
    http2 on;
    server_name shop.example.com;
    client_max_body_size 5m;
    location /api/ {
        proxy_pass http://app;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 30s;
    }
    location / { root /srv/www; try_files $uri /index.html; }
}
```

A **forward proxy** is the opposite: it sits in front of clients (a corporate proxy). An
**API gateway** is a reverse proxy with API features (keys, quotas, transformations).

## Who is the client? Forwarded headers

Behind a proxy, the TCP connection comes from the proxy. Proxies pass the original details
in headers: `X-Forwarded-For` (a list, each proxy appending the address it saw),
`X-Forwarded-Proto`, `X-Forwarded-Host`, or the standard `Forwarded: for=...;proto=https`
(RFC 7239). Any client can send these headers too, so:

- Trust them **only** when the connection comes from a known proxy, and read
  `X-Forwarded-For` **from the right**, skipping your own proxies; the first other address is
  the client. Taking the leftmost value lets anybody choose their IP for your rate limiter.
- Configure it in the framework instead of by hand where you can: Spring Boot
  `server.forward-headers-strategy=native` with Tomcat's `RemoteIpValve` and its
  `internal-proxies`, Express `app.set('trust proxy', ...)`, ASP.NET `ForwardedHeadersOptions`
  with `KnownProxies`.
- The scheme matters for redirects and secure cookies: without it the app thinks every
  request is plain `http`.

## The twelve-factor app

Twelve-factor (Heroku, 2011) is a checklist for services that deploy anywhere and scale out:

| Factor | In practice |
| --- | --- |
| 1. Codebase | one repository per service, many deploys |
| 2. Dependencies | declared and isolated (Maven, lock files), nothing assumed on the host |
| 3. **Config** | in the **environment**, not in the code: URLs, credentials, flags; one build for every environment |
| 4. Backing services | databases, queues and caches are attached resources, swappable by changing config |
| 5. Build, release, run | an immutable build, combined with config into a release, then run |
| 6. **Processes** | stateless; sessions and files go to backing services |
| 7. Port binding | the service exports HTTP by binding a port (`PORT`) |
| 8. Concurrency | scale by running more processes |
| 9. **Disposability** | fast startup, **graceful shutdown** on SIGTERM |
| 10. Dev/prod parity | the same backing services in development (containers help) |
| 11. **Logs** | an event stream to stdout; the platform collects it |
| 12. Admin processes | migrations and one-off tasks run as the same release |

Two practices follow from factor 3: **validate the whole configuration at startup** and
fail with every problem listed, and **never log secrets**; prefer a secrets manager or
mounted files for credentials, injected at run time. Factors 6 and 9 together mean: on
SIGTERM, stop accepting new requests (fail the readiness probe), finish the in-flight ones
within a grace period, close pools and exit. Spring Boot does this with
`server.shutdown=graceful` and `spring.lifecycle.timeout-per-shutdown-phase`. Modern
additions (sometimes called "beyond twelve-factor") add telemetry, health endpoints,
API-first design and security.

## Summary

- Application servers run your code; web servers and proxies sit in front of them.
- Reverse proxies terminate TLS, balance load, route, buffer, compress and limit.
- Trust forwarded headers only from known proxies, and read X-Forwarded-For from the right.
- Twelve-factor: config in the environment, stateless processes, port binding, disposability,
  logs to stdout.
- Validate configuration at startup, redact secrets, shut down gracefully.

## Further reading

- The Twelve-Factor App: <https://12factor.net/>
- nginx documentation, "NGINX Reverse Proxy": <https://docs.nginx.com/nginx/admin-guide/web-server/reverse-proxy/>
- RFC 7239, "Forwarded HTTP Extension": <https://www.rfc-editor.org/rfc/rfc7239>
- MDN, "X-Forwarded-For" (security and privacy concerns): <https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For>
- Spring Boot reference, "Running Behind a Front-end Proxy Server" and "Graceful Shutdown": <https://docs.spring.io/spring-boot/how-to/webserver.html>
