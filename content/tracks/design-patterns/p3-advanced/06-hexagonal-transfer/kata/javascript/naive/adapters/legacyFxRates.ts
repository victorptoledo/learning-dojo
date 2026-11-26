import { RateUnavailableError } from "../domain/model.ts";
import type { ExchangeRates } from "../domain/ports.ts";
import { roundHalfEven } from "../domain/rounding.ts";
import type { LegacyFxFeed } from "../legacy/fxFeed.ts";

/**
 * Anti-corruption layer: turns the 2009 feed's "EURUSD=1.0842" strings and "N/A" answers into
 * the domain's rates and errors, and inverts pairs the feed knows only one way.
 */
export class LegacyFxRates implements ExchangeRates {
  private readonly feed: LegacyFxFeed;

  constructor(feed: LegacyFxFeed) {
    this.feed = feed;
  }

  rate(from: string, to: string): number {
    const direct = parse(this.feed.quote(from + to));
    if (direct !== undefined) {
      return direct;
    }
    const inverse = parse(this.feed.quote(to + from));
    if (inverse !== undefined) {
      return roundHalfEven(1 / inverse, 6);
    }
    throw new RateUnavailableError(`${from} to ${to}`);
  }
}

function parse(answer: string): number | undefined {
  const equals = answer.indexOf("=");
  return equals < 0 ? undefined : Number(answer.slice(equals + 1));
}
