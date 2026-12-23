# Checkpoint 3: The Secure Edge

This checkpoint closes the **Secure Edge** phase. It has two parts, and you need both:

1. **The quiz** (press **Q**): eight questions over the whole phase. You need 7 right.
2. **The integration kata** (press **Enter**): a reachability analyzer that finds the step that
   stops a connection and says whether the client sees a timeout or a refusal.

Do them in any order. Before you start, review:

| Lesson | Ask yourself |
| --- | --- |
| NAT and firewalls | Why must a stateless filter allow ports 1024 to 65535? What happens to an idle connection? |
| TLS | What can an observer still see with TLS 1.3? What does a missing intermediate certificate break, and for whom? |
| Proxies and HTTP at the edge | Which `X-Forwarded-For` value can you trust? How do you choose timeouts along a chain? |
| VPNs and tunnels | Why does a tunnel lower the MTU, and what does it look like when nobody noticed? |

> [!TIP]
> If a quiz question surprises you, open the lesson it comes from again before retrying. The
> explanation after each answer says which idea it tests.
