import type { Database } from "./database.ts";
import { ONE, type RateMillionths, type RateQuote } from "./money.ts";
import { ratesUnavailable } from "./problems.ts";
import { type RateProvider, TransientError } from "./rateProvider.ts";
import { type CircuitBreaker, CircuitOpenError, type RetryPolicy } from "./resilience.ts";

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
    if (from === to) return { rate: ONE, stale: false };
    const pair = `${from}:${to}`;
    try {
      const rate = await this.#fetch(from, to);
      this.database.saveRate(pair, rate);
      return { rate, stale: false };
    } catch (error) {
      if (!(error instanceof TransientError || error instanceof CircuitOpenError)) throw error;
      const last = this.database.lastRate(pair);
      if (last === undefined) throw ratesUnavailable(this.breaker.openMs);
      return { rate: last, stale: true };
    }
  }

  /** Retries timeouts; an open circuit or an unknown currency ends it at once. */
  async #fetch(from: string, to: string): Promise<RateMillionths> {
    for (let attempt = 1; ; ) {
      try {
        return await this.breaker.call(() => this.provider.rate(from, to));
      } catch (error) {
        if (!(error instanceof TransientError) || attempt === this.retry.maxAttempts) throw error;
      }
      attempt++;
      await this.sleep(this.retry.delayBefore(attempt));
    }
  }
}
