# Proxies and Load Balancers at the HTTP Edge

Your server almost never talks to the user. It talks to a proxy, that talks to another proxy. Each one
opens its own connection, with its own timers, and may change the request. Most mysteries in production HTTP
live in these joints.

## Who represents whom

- A **forward proxy** stands for the *clients*: a company's exit to the internet, with rules and logs. The client knows about it. For HTTPS it is asked to open a
  tunnel: `CONNECT api.example.com:443`.
- A **reverse proxy** stands for the *servers*: NGINX, Envoy, HAProxy, a CDN, a cloud balancer. The client thinks that it is the site.

## Layer 4 or layer 7

| | Layer 4 | Layer 7 |
| --- | --- | --- |
| Works with | connections | requests |
| Sees | addresses, ports, SNI | method, path, headers, cookies |
| Can | forward very fast, any protocol | route by path, retry, cache, compress, add headers |
| TLS | usually passes through | ends here |
| Balances | whole connections | each request |

A detail that surprises people: HTTP/2 and gRPC keep **one** long connection with many requests. A layer 4 balancer sends all of
them to the same server. For those you need layer 7, or balancing in the client.

## The client's address

After a proxy, the TCP connection comes from the proxy. The original address travels in a header:

```text
X-Forwarded-For: 203.0.113.7, 198.51.100.20
                 client       first proxy        (each proxy ADDS on the right what it saw)
```

The client can send that header too, with any content. The rule: **count from the right**, skipping the proxies that *you* run, and take the first address
that is not yours. Everything further left is only a claim. The same goes for `X-Forwarded-Proto`, `X-Forwarded-Host` and the standard `Forwarded` (RFC 7239).

At layer 4 there are no headers, so balancers use the **PROXY protocol**: a line with the addresses before the first byte. Both
sides must agree, or the server reads it as garbage. And if someone can reach your server **without** going through the proxy, none of this can be
trusted: close that way in the firewall.

## Timeouts in a chain

Every step has three: **connect** (1 to 5 s is plenty inside a network), **request** (how long to wait for the answer) and **idle** (how long to keep an unused connection).

- **Request timeouts get shorter towards the inside.** If the application gives up at 10 s, NGINX at 15 and the balancer at 20, the error comes from the one who knows why. The other way round, the
  client gets a 504 while the application goes on working for nobody.
- **Idle timeouts get longer towards the inside.** The proxy reuses connections. If the *backend* closes an idle one at the same moment that the proxy sends a request on it, the
  request dies with a 502. So the backend waits longer than its proxy. A classic: Node.js closes after 5 s, and many cloud balancers after 60.

## Reading the 5xx

| Code | The proxy says | Look at |
| --- | --- | --- |
| `502 Bad Gateway` | "I got a refused or broken connection, or nonsense, from the backend" | a crashed process, the wrong port, the keep-alive race, a protocol mismatch |
| `503 Service Unavailable` | "I have no healthy backend, or I am overloaded" | health checks, a deployment, limits |
| `504 Gateway Timeout` | "I waited and gave up" | a slow backend, or a firewall that drops |

First find out **who** wrote the response: the `Server` or `Via` header, the style of the page, and which logs have the request and which do not. A request ID that every step logs makes this a search instead of an investigation.

## HTTP versions, seen from the network

| | Connections | A lost packet stops | Handshake |
| --- | --- | --- | --- |
| HTTP/1.1 | several per site, one request at a time each | that connection | TCP + TLS |
| HTTP/2 | one, with many streams | **all** the streams | TCP + TLS |
| HTTP/3 | one, over QUIC (UDP 443) | only its own stream | joined, 1 RTT |

HTTP/3 also survives a change of network: the connection has an ID and is not tied to the 4-tuple. Browsers learn about it from the `Alt-Svc` header or the `HTTPS` DNS record, and go back to HTTP/2 if UDP 443 is
blocked. Between your proxy and your servers, on a good local network, HTTP/1.1 with keep-alive is perfectly fine.

## Long connections and deployments

- **WebSockets** start as HTTP (`Upgrade`) and then stay open. The proxy must be told to allow it, and its idle timer applies: send pings.
- **Server-sent events** and streaming need response buffering turned off in the proxy.
- **Draining**: when a server leaves, the balancer stops sending *new* requests and waits for the ones in progress. The server must
  first fail its health check or be removed, then finish its work, then exit. If it exits first, users see 502.
- **Retries** at the proxy hide small failures, but only for requests that are safe to repeat, and with a limit: three layers that
  try three times each turn one request into 27.

## Summary

- Layer 4 balances connections, layer 7 balances requests; HTTP/2 needs layer 7.
- Trust `X-Forwarded-For` only from the right, only as far as your own proxies.
- Request timeouts shrink towards the backend; idle timeouts grow towards it.
- 502 broken, 503 nobody available, 504 too slow; find out who said it.

## Further reading

- RFC 9110, "HTTP Semantics", sections 7.6 and 15.6 (intermediaries, 5xx): <https://www.rfc-editor.org/rfc/rfc9110>
- RFC 9114, "HTTP/3": <https://www.rfc-editor.org/rfc/rfc9114>
- HAProxy, "The PROXY protocol": <https://www.haproxy.org/download/3.0/doc/proxy-protocol.txt>
- MDN, "X-Forwarded-For", with the security notes: <https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For>
- NGINX, `ngx_http_proxy_module`: <https://nginx.org/en/docs/http/ngx_http_proxy_module.html>
