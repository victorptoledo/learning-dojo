# Sidequest: Live dashboard

A dashboard that works on your laptop is a demo. In production it also has to start with the
right settings, say whether it is ready, tell you what it is doing, stay inside a performance
budget and push updates to browsers that come and go. You build that back end in `live.ts`
(TypeScript run by Node.js), in four stages:

1. **Config:** typed settings from the environment and readiness checks.
2. **Observability:** trace context, structured logs and RED metrics.
3. **Performance:** a budget, Server-Timing and a cache that coalesces misses.
4. **Real time:** Server-Sent Events with replay and heartbeats.

How it is checked: `node --test` runs the tests in `tests/` after `tsc` type-checks the code.
Locally: `npm install`, then `npm test`.

When you are done, `[A]` copies a review prompt: ask an AI what would break first if this
dashboard went from 100 to 100,000 open connections, and which of your choices would change.
