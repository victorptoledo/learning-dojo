/** The exchange-rates service, a remote dependency. Written for you. */
import type { RateMillionths } from "./money.ts";

/** A failure worth retrying: a timeout, a dropped connection, a 503. */
export class TransientError extends Error {
  override name = "TransientError";
}

/** The service does not know this pair: the request is wrong, and retrying will not help. */
export class UnknownCurrencyError extends Error {
  override name = "UnknownCurrencyError";

  constructor(from: string, to: string) {
    super(`no rate from ${from} to ${to}`);
  }
}

export interface RateProvider {
  /** How many `to` one `from` buys. Rejects with `TransientError` or `UnknownCurrencyError`. */
  rate(from: string, to: string): Promise<RateMillionths>;
}

/** Fixed rates, and it can be told to time out or go down. */
export class FakeRates implements RateProvider {
  readonly rates = new Map<string, RateMillionths>([
    ["USD:EUR", 913_700],
    ["USD:GBP", 785_400],
    ["EUR:USD", 1_094_500],
  ]);
  /** This many calls time out. */
  failuresLeft = 0;
  /** While true, every call fails. */
  down = false;
  /** How many times the service was called. */
  calls = 0;

  async rate(from: string, to: string): Promise<RateMillionths> {
    this.calls++;
    if (this.down) throw new TransientError("rates service unavailable");
    if (this.failuresLeft > 0) {
      this.failuresLeft--;
      throw new TransientError("rates service timed out");
    }
    const rate = this.rates.get(`${from}:${to}`);
    if (rate === undefined) throw new UnknownCurrencyError(from, to);
    return rate;
  }
}
