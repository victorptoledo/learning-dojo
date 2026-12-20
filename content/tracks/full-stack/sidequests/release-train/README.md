# Sidequest: Release train

Shipping every day is safe only when every step of the way checks itself: the API still
honours what its consumers rely on, CI rebuilds everything a change can break and nothing
else, the infrastructure plan does not delete the database, new code hides behind a flag and
reaches users a slice at a time. You build those checks in `release.ts` (TypeScript run by
Node.js), in five stages:

1. **Contracts:** consumer-driven contracts with matchers, verified against the provider.
2. **Affected:** what a change in a monorepo can break, the build order, and the boundaries
   between packages.
3. **Provisioning:** a plan from desired and actual infrastructure.
4. **Flags:** targeting, stable rollouts, a kill switch and stale flags.
5. **Canary:** promote, wait or roll back, step by step.

How it is checked: `node --test` runs the tests in `tests/` after `tsc` type-checks the code.
Locally: `npm install`, then `npm test`.

When you are done, `[A]` copies a review prompt: describe your last bad release and ask an AI
which of these five checks would have stopped it, and at what cost to delivery speed.
