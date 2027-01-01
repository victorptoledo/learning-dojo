import type { Now } from "./decision.ts";

const NANOSECONDS_PER_MS = 1_000_000n;

/**
 * A token bucket: starts full and refills continuously.
 *
 * Tokens are counted in nanoseconds of refill, so the arithmetic is exact: one token is worth
 * `period` units, and every elapsed nanosecond adds `refill` units.
 */
export class TokenBucket {
  readonly #period: bigint;
  readonly #refill: bigint;
  readonly #full: bigint;
  readonly #now: Now;
  #units: bigint;
  #last: bigint;

  constructor(capacity: number, refillTokens: number, periodMs: number, now: Now = process.hrtime.bigint) {
    if (capacity < 1 || refillTokens < 1 || periodMs <= 0) {
      throw new RangeError("capacity, refill and period must be positive");
    }
    this.#period = BigInt(periodMs) * NANOSECONDS_PER_MS;
    this.#refill = BigInt(refillTokens);
    this.#full = BigInt(capacity) * this.#period;
    this.#units = this.#full;
    this.#now = now;
    this.#last = now();
  }

  /** Takes the tokens if they are all there; otherwise takes nothing. */
  tryAcquire(tokens = 1): boolean {
    const needed = BigInt(tokens) * this.#period;
    if (this.#refilled() < needed) return false;
    this.#units -= needed;
    return true;
  }

  /** Whole tokens now. */
  available(): number {
    return Number(this.#refilled() / this.#period);
  }

  /** How long until one token is available, in whole milliseconds: 0 if one already is. */
  retryAfterMs(): number {
    const missing = this.#period - this.#refilled();
    return missing <= 0n ? 0 : Number(divideUp(missing, this.#refill * NANOSECONDS_PER_MS));
  }

  /** The units now. */
  #refilled(): bigint {
    const now = this.#now();
    const units = this.#units + (now - this.#last) * this.#refill;
    this.#units = units < this.#full ? units : this.#full;
    this.#last = now;
    return this.#units;
  }
}

const divideUp = (a: bigint, b: bigint) => (a + b - 1n) / b;
