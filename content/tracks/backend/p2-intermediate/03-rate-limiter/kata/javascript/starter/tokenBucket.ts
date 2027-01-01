import type { Now } from "./decision.ts";

/** A token bucket: starts full and refills continuously. */
export class TokenBucket {
  constructor(capacity: number, refillTokens: number, periodMs: number, now: Now = process.hrtime.bigint) {
    // TODO: check the arguments and start full.
    void [capacity, refillTokens, periodMs, now];
  }

  /** Takes the tokens if they are all there; otherwise takes nothing. */
  tryAcquire(tokens = 1): boolean {
    throw new Error(`todo refill, then take ${tokens} or nothing`);
  }

  /** Whole tokens now. */
  available(): number {
    throw new Error("todo refill, then count the whole tokens");
  }

  /** How long until one token is available, in whole milliseconds: 0 if one already is. */
  retryAfterMs(): number {
    throw new Error("todo refill, then work out the wait");
  }
}
