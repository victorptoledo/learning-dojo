# Sidequest: Polite client

The katas of this track build the server side: cursors, idempotency keys, ETags. An API is only
as good as its clients, though: a client that retries a payment without a key charges twice,
one that ignores `Retry-After` hammers a server that asked for a break, one that never caches
pays for every request. You write the client, in four stages:

1. **Retries:** only for requests that are safe to repeat, with exponential backoff and full
   jitter, or the wait the server asked for.
2. **The API client:** JSON headers, one idempotency key per `POST` kept across its retries, and
   warnings when the server says an endpoint is deprecated.
3. **A private cache:** fresh responses served locally, stale ones revalidated with their ETag,
   writes that invalidate.
4. **Pages:** a walk through `Link: <...>; rel="next"` headers that stops on loops and failures.

How it is checked:

- The starter declares `Request`, `Response`, `Transport` and `Sleeper`, and `RetryingClient`'s
  constructor. Every layer is a `Transport` wrapping another, so the tests stack yours on a
  scripted server that records every request.
- Time comes from a `Clock`, waits go to a `Sleeper` and jitter comes from a `RandomGenerator`:
  the tests pass fakes and compare the exact waits.
- Plain Java 25, no libraries. `src/test` is yours.

When you are done, `[A]` copies a review prompt: ask an AI in which order these layers should
be stacked (does the cache go inside or outside the retries?) and why.
