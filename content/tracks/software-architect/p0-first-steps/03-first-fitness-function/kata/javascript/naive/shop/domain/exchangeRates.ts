/** A port: what the domain needs to know about currencies, in its own words. */
export interface ExchangeRates {
  /** How many millionths of a euro one unit of `currency` is worth. */
  toEuro(currency: string): number;
}
