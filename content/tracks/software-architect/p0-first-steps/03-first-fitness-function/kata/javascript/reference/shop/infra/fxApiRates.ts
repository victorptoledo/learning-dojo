import type { ExchangeRates } from "../domain/exchangeRates.ts";
import { FxApiClient } from "./fxApiClient.ts";

/** The adapter: the domain's port, implemented with the currency API. */
export class FxApiRates implements ExchangeRates {
  readonly #client: FxApiClient;

  constructor(client: FxApiClient) {
    this.#client = client;
  }

  toEuro(currency: string): number {
    return this.#client.quote(currency + "EUR");
  }
}
