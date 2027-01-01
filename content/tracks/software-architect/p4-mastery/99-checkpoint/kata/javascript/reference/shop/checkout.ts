import type { Category, Pricing } from "./pricing/api.ts";

/** One line of a cart. */
export interface CartLine {
  readonly sku: string;
  readonly category: Category;
  readonly unitPriceCents: number;
  readonly quantity: number;
}

/** Totals a cart through the pricing port: it cannot tell which engine answers. */
export class Checkout {
  readonly #pricing: Pricing;

  constructor(pricing: Pricing) {
    this.#pricing = pricing;
  }

  totalCents(lines: readonly CartLine[], member: boolean): number {
    return lines
      .map(({ category, unitPriceCents, quantity }) => ({ category, unitPriceCents, quantity, member }))
      .reduce((sum, request) => sum + this.#pricing.priceCents(request), 0);
  }
}
