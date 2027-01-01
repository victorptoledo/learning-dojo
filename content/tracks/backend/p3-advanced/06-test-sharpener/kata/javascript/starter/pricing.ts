import type { Line, Tier } from "./cart.ts";

/**
 * The amount to charge, in cents. Given and correct: the rules your tests must pin down. Do not
 * change this file.
 */
export function total(lines: readonly Line[], coupon: string | null, tier: Tier): number {
  if (lines.length === 0) throw new RangeError("empty cart");
  let subtotal = 0;
  for (const { sku, unitCents, quantity } of lines) {
    if (quantity < 1 || quantity > 100) throw new RangeError(`quantity must be between 1 and 100: ${sku}`);
    const lineTotal = unitCents * quantity;
    subtotal += quantity >= 10 ? Math.floor((lineTotal * 90) / 100) : lineTotal;
  }
  if (coupon !== null) {
    if (coupon !== "SAVE5") throw new RangeError(`unknown coupon: ${coupon}`);
    if (subtotal >= 5_000) subtotal -= 500;
  }
  if (tier === "GOLD") subtotal = Math.floor((subtotal * 95) / 100);
  if (subtotal < 3_000) subtotal += 499;
  return subtotal;
}
