import type { Decision, Now } from "./decision.ts";

/** One token bucket per client: an API key, a user id or an IP address. */
export class RateLimiter {
  constructor(capacity: number, refillTokens: number, periodMs: number, now: Now = process.hrtime.bigint) {
    // TODO: remember what a new bucket needs.
    void [capacity, refillTokens, periodMs, now];
  }

  check(client: string): Decision {
    throw new Error(`todo decide with the bucket of ${client}`);
  }
}
