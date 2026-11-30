/** The account cannot pay this much. */
export class InsufficientFundsError extends Error {
  override name = "InsufficientFundsError";
}

/** No exchange rate is known for a pair of currencies. */
export class RateUnavailableError extends Error {
  override name = "RateUnavailableError";
}

/** A bank account as a frozen value: changes give a new account. */
export class Account {
  readonly id: string;
  readonly currency: string;
  readonly balanceCents: number;

  constructor(id: string, currency: string, balanceCents: number) {
    this.id = id;
    this.currency = currency;
    this.balanceCents = balanceCents;
    Object.freeze(this);
  }

  withdraw(cents: number): Account {
    if (cents > this.balanceCents) {
      throw new InsufficientFundsError(`insufficient funds in ${this.id}`);
    }
    return new Account(this.id, this.currency, this.balanceCents - cents);
  }

  deposit(cents: number): Account {
    return new Account(this.id, this.currency, this.balanceCents + cents);
  }
}

/** What a completed transfer did. */
export interface Transfer {
  readonly from: string;
  readonly to: string;
  readonly debitedCents: number;
  readonly creditedCents: number;
  readonly rate: number;
}
