import type { CircuitBreaker } from "./circuitBreaker.ts";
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
    throw new Error(`todo retry transient failures of ${call.name}, with a delay before each new attempt`);
  }
}
