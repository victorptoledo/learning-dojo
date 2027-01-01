import type { Decision, Now } from "./decision.ts";
import { TokenBucket } from "./tokenBucket.ts";

/** One token bucket per client: an API key, a user id or an IP address. */
export class RateLimiter {
  readonly #buckets = new Map<string, TokenBucket>();
  readonly #newBucket: () => TokenBucket;

  constructor(capacity: number, refillTokens: number, periodMs: number, now: Now = process.hrtime.bigint) {
    this.#newBucket = () => new TokenBucket(capacity, refillTokens, periodMs, now);
  }

  check(client: string): Decision {
    let bucket = this.#buckets.get(client);
    if (!bucket) {
      bucket = this.#newBucket();
      this.#buckets.set(client, bucket);
    }
    const allowed = bucket.tryAcquire();
    return { allowed, remaining: bucket.available(), retryAfterMs: allowed ? 0 : bucket.retryAfterMs() };
  }
}
