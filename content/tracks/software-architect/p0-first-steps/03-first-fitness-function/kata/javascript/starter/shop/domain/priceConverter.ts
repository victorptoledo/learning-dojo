import { FxApiClient } from "../infra/fxApiClient.ts";
import { divideHalfEven } from "./rounding.ts";

/** Converts prices to euros, which is what the accounts are kept in. */
export class PriceConverter {
  readonly #client = new FxApiClient();

  toEuroCents(cents: number, currency: string): number {
    if (currency === "EUR") return cents;
    return divideHalfEven(cents * this.#client.quote(currency + "EUR"), 1_000_000);
  }
}
