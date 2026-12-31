import { PriceEngine } from "../legacy/priceEngine.ts";

/** One line of a cart. `categoryCode` is a code of the pricing engine. */
export interface CartLine {
  readonly sku: string;
  readonly categoryCode: string;
  readonly unitPriceCents: number;
  readonly quantity: number;
}

/** Totals a cart, straight from the legacy engine. */
export class Checkout {
  readonly #engine = new PriceEngine();

  totalCents(lines: readonly CartLine[], member: boolean): number {
    const customer = member ? "M" : "G";
    return lines
      .map((line) => this.#engine.calc(line.categoryCode, line.unitPriceCents, line.quantity, customer))
      .reduce((sum, cents) => sum + cents, 0);
  }
}
