// The treasury department's rate feed, written in 2009. You cannot change it.

const QUOTES: Record<string, string> = { EURUSD: "1.0842", GBPEUR: "1.1650", USDJPY: "151.20" };

/**
 * Ask for a pair such as "EURUSD" and it answers "EURUSD=1.0842", or "N/A" when it has no quote
 * for that pair. It only knows each pair in one direction.
 */
export class LegacyFxFeed {
  quote(pair: string): string {
    const rate = QUOTES[pair];
    return rate === undefined ? "N/A" : `${pair}=${rate}`;
  }
}
