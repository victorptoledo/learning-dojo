/** A bank account. Anyone can change its balance at any time. */
export class Account {
  readonly id: string;
  readonly currency: string;
  balanceCents: number;

  constructor(id: string, currency: string, balanceCents: number) {
    this.id = id;
    this.currency = currency;
    this.balanceCents = balanceCents;
  }
}

/** The account cannot pay this much. */
export class InsufficientFundsError extends Error {
  override name = "InsufficientFundsError";
}

/** No exchange rate is known for a pair of currencies. */
export class RateUnavailableError extends Error {
  override name = "RateUnavailableError";
}
