# Sidequest: Dashboard back end

A dashboard that works on your laptop is a demo. In production it also has to start with the
right settings, say whether it is ready, tell you what broke in your users' browsers, stay inside
a performance budget and share a database that has fewer connections than you have instances.
The Advanced phase traced requests on the server and streamed live updates. You build the rest
of that back end in `live.ts` (TypeScript run by Node.js), in four stages:

1. **Config:** typed settings from the environment and readiness checks.
2. **What the browser saw:** source maps decoded to turn minified stack traces into source
   lines, errors grouped by fingerprint, and Core Web Vitals per page and device.
3. **Performance:** a budget, Server-Timing and a cache that coalesces misses.
4. **Connection pool:** connections reused, callers queued with a timeout, broken connections
   replaced and idle ones closed, and a size that fits the database.

How it is checked: `node --test` runs the tests in `tests/` after `tsc` type-checks the code.
Locally: `npm install`, then `npm test`.

When you are done, `[A]` copies a review prompt: ask an AI what would break first if this
dashboard went from 2 to 200 instances, and which of your settings would change.
