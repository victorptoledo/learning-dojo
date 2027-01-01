import type { ExchangeRates } from "./exchangeRates.ts";
import { divideHalfEven } from "./rounding.ts";

/** Converts prices to euros, which is what the accounts are kept in. */
export class PriceConverter {
  readonly #rates: ExchangeRates;

  constructor(rates: ExchangeRates) {
    this.#rates = rates;
  }

  toEuroCents(cents: number, currency: string): number {
    if (currency === "EUR") return cents;
    return divideHalfEven(cents * this.#rates.toEuro(currency), 1_000_000);
  }
}
