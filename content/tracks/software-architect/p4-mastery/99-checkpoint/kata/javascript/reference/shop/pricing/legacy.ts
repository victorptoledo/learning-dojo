import { PriceEngine } from "../../legacy/priceEngine.ts";
import type { Category, PriceRequest, Pricing } from "./api.ts";

const CODES: Readonly<Record<Category, string>> = { books: "BK", electronics: "EL", grocery: "GR" };

/** The adapter that keeps the legacy engine's strings out of the rest of the shop. */
export class LegacyPricing implements Pricing {
  readonly #engine: PriceEngine;

  constructor(engine: PriceEngine) {
    this.#engine = engine;
  }

  priceCents({ category, unitPriceCents, quantity, member }: PriceRequest): number {
    return this.#engine.calc(CODES[category], unitPriceCents, quantity, member ? "M" : "G");
  }
}
