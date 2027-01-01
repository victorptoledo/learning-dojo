export interface RetryOptions {
  readonly maxAttempts: number;
  readonly initialDelayMs: number;
  /** The waits grow by this factor, up to `maxDelayMs`. */
  readonly multiplier: number;
  readonly maxDelayMs: number;
}

/** How often to try, and how long to wait. */
export class RetryPolicy {
  readonly options: RetryOptions;

  constructor(options: RetryOptions) {
    this.options = options;
  }

  /** The wait in ms before attempt number `attempt` (2 is the first retry). */
  delayBefore(attempt: number): number {
    const { initialDelayMs, multiplier, maxDelayMs } = this.options;
    return attempt < 2 ? 0 : Math.min(initialDelayMs * multiplier ** (attempt - 2), maxDelayMs);
  }
}
