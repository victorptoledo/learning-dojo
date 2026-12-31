const QUOTES = new Map([
  ["USDEUR", 920_000],
  ["GBPEUR", 1_170_000],
  ["BRLEUR", 170_000],
]);

/** Stands in for a currency HTTP API: in production it needs a network and a key. Do not change it. */
export class FxApiClient {
  /** The price of one unit of the first currency, in millionths of the second, for a pair such as "USDEUR". */
  quote(pair: string): number {
    const rate = QUOTES.get(pair);
    if (rate === undefined) throw new RangeError(`no quote for ${pair}`);
    return rate;
  }
}
