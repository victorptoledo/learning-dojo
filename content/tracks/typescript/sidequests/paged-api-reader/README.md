# Sidequest: Paged API reader

Every big API pages its results: GitHub, Stripe and Slack give you 100 items and a cursor
for the next 100. Code that syncs from them must not load everything into memory, must not
fetch pages nobody reads, must survive `429 Too Many Requests`, and must pick up where it
stopped after a crash. Build that library, `crawler.ts`, as async generators.

```ts
const orders = withRetry(rateLimited(fetchOrders, { perSecond: 5, clock }), { attempts: 4, baseMs: 200, clock });
for await (const { item, checkpoint } of resumable(orders, await loadCheckpoint())) {
  await save(item);
  await storeCheckpoint(checkpoint);
}
```

Four stages: one lazy stream from many pages, several sorted feeds merged into one, retries
and rate limits under a clock you control, and checkpoints that resume exactly.

- `npm test` type-checks everything (`tsc`, strict) and runs your tests and the dojo's with
  Node.js's own runner. The `*.types.ts` tests are checked by the compiler only.
- No network and no real waiting: the tests give you a fake API and a fake clock. Nothing
  needs a package beyond TypeScript itself.

When you are done, `[A]` copies a review prompt: ask an AI about your design.
