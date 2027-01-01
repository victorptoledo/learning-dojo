import type { Line, Tier } from "../cart.ts";

const bug = process.env.PRICING_BUG;

/** The pricing rules with one bug, named by the environment variable PRICING_BUG. */
export function total(lines: readonly Line[], coupon: string | null, tier: Tier): number {
  if (lines.length === 0) {
    if (bug === "empty-cart") return 499;
    throw new RangeError("empty cart");
  }
  const low = bug === "quantity-zero" ? 0 : 1;
  const high = bug === "quantity-101" ? 101 : 100;
  let subtotal = 0;
  for (const { sku, unitCents, quantity } of lines) {
    if (quantity < low || quantity > high) throw new RangeError(`quantity must be between 1 and 100: ${sku}`);
    const isBulk = bug === "bulk-boundary" ? quantity > 10 : quantity >= 10;
    if (!isBulk) subtotal += unitCents * quantity;
    else if (bug === "unit-rounding") subtotal += Math.floor((unitCents * 90) / 100) * quantity;
    else subtotal += Math.floor((unitCents * quantity * 90) / 100);
  }
  if (bug === "gold-before-coupon" && tier === "GOLD") subtotal = Math.floor((subtotal * 95) / 100);
  if (coupon !== null) {
    if (coupon !== "SAVE5") {
      if (bug !== "unknown-coupon") throw new RangeError(`unknown coupon: ${coupon}`);
    } else if (bug === "coupon-boundary" ? subtotal > 5_000 : subtotal >= 5_000) {
      subtotal -= 500;
    }
  }
  if (bug !== "gold-before-coupon" && tier === "GOLD") {
    const round = bug === "gold-rounding" ? Math.round : Math.floor;
    subtotal = round((subtotal * 95) / 100);
  }
  if (bug === "shipping-boundary" ? subtotal <= 3_000 : subtotal < 3_000) subtotal += 499;
  return subtotal;
}
