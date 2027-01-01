import type { PriceRequest, Pricing } from "./api.ts";

const ECO_FEE_CENTS = 150;
const SMALL_ORDER_CENTS = 1000;
const HANDLING_CENTS = 300;

/** The new pricing rules: the same results as the legacy engine, one small rule per category. */
export class ModernPricing implements Pricing {
  priceCents({ category, unitPriceCents, quantity, member }: PriceRequest): number {
    if (!Number.isInteger(quantity) || quantity < 1 || !Number.isInteger(unitPriceCents) || unitPriceCents < 0) {
      throw new RangeError("bad line");
    }
    const base = unitPriceCents * quantity;
    switch (category) {
      case "books":
        return books(base, quantity, member);
      case "electronics":
        return electronics(base, quantity);
      case "grocery":
        return grocery(base, member);
    }
  }
}

function books(base: number, quantity: number, member: boolean): number {
  const price = member ? percentOf(base, 95) : base;
  return quantity >= 10 ? percentOf(price, 90) : price;
}

function electronics(base: number, quantity: number): number {
  const price = quantity >= 3 ? percentOf(base, 97) : base;
  return price + ECO_FEE_CENTS * quantity;
}

function grocery(base: number, member: boolean): number {
  const price = base < SMALL_ORDER_CENTS ? base + HANDLING_CENTS : base;
  return member ? percentOf(price, 90) : price;
}

/** Rounds down at every step, as the invoices always have. */
function percentOf(cents: number, percent: number): number {
  return Math.floor((cents * percent) / 100);
}
