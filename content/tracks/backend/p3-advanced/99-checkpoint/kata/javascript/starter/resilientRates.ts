import type { Database } from "./database.ts";
import type { RateQuote } from "./money.ts";
import type { RateProvider } from "./rateProvider.ts";
import type { CircuitBreaker, RetryPolicy } from "./resilience.ts";

/** Asks the rates service, and survives it. */
export class ResilientRates {
  readonly provider: RateProvider;
  readonly retry: RetryPolicy;
  readonly breaker: CircuitBreaker;
  readonly sleep: (ms: number) => Promise<unknown>;
  readonly database: Database;

  constructor(
    provider: RateProvider,
    retry: RetryPolicy,
    breaker: CircuitBreaker,
    sleep: (ms: number) => Promise<unknown>,
    database: Database,
  ) {
    this.provider = provider;
    this.retry = retry;
    this.breaker = breaker;
    this.sleep = sleep;
    this.database = database;
  }

  /** The current rate, or the last known one while the service cannot answer. */
  async rate(from: string, to: string): Promise<RateQuote> {
    throw new Error(`todo retry ${from}:${to} through the breaker, and fall back on the last known rate`);
  }
}
