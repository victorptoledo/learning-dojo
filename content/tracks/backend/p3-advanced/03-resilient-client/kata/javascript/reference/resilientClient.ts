import type { CircuitBreaker } from "./circuitBreaker.ts";
import { TransientError } from "./errors.ts";
import type { RetryPolicy } from "./retryPolicy.ts";

/** Calls through the circuit breaker and retries transient failures with backoff. */
export class ResilientClient {
  readonly retry: RetryPolicy;
  readonly breaker: CircuitBreaker;
  readonly sleep: (ms: number) => Promise<void>;

  constructor(retry: RetryPolicy, breaker: CircuitBreaker, sleep: (ms: number) => Promise<void>) {
    this.retry = retry;
    this.breaker = breaker;
    this.sleep = sleep;
  }

  /** The result of the first attempt that works. */
  async execute<T>(call: () => Promise<T>): Promise<T> {
    for (let attempt = 1; ; attempt++) {
      try {
        return await this.breaker.call(call);
      } catch (error) {
        if (!(error instanceof TransientError) || attempt >= this.retry.options.maxAttempts) throw error;
      }
      await this.sleep(this.retry.delayBefore(attempt + 1));
    }
  }
}
