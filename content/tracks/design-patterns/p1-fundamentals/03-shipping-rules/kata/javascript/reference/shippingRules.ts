// The built-in rules, each usable and testable on its own, and the factory that names them.
import type { Parcel } from "./parcel.ts";
import type { ShippingRule } from "./shippingRule.ts";

export const standard: ShippingRule = (parcel) => {
  let price = 499 + startedKilos(parcel.grams - 2000) * 150;
  if (abroad(parcel)) price += 700;
  return price + fragileSurcharge(parcel);
};

export const express: ShippingRule = (parcel) => {
  let price = 1299 + startedKilos(parcel.grams) * 250;
  if (abroad(parcel)) price *= 2;
  return price + fragileSurcharge(parcel);
};

export const pickup: ShippingRule = (parcel) => {
  if (parcel.grams > 10_000) throw new RangeError("pickup points take parcels up to 10 kg");
  if (abroad(parcel)) throw new RangeError("pickup points exist only in PT");
  return 199;
};

export const freight: ShippingRule = (parcel) => {
  if (parcel.grams < 30_000) throw new RangeError("freight starts at 30 kg");
  return 4500 + startedKilos(parcel.grams) * 80;
};

/** The rules the shop offers today, by method name. */
export function builtIn(): Map<string, ShippingRule> {
  return new Map([
    ["standard", standard],
    ["express", express],
    ["pickup", pickup],
    ["freight", freight],
  ]);
}

function startedKilos(grams: number): number {
  return grams <= 0 ? 0 : Math.ceil(grams / 1000);
}

function abroad(parcel: Parcel): boolean {
  return parcel.country !== "PT";
}

function fragileSurcharge(parcel: Parcel): number {
  return parcel.fragile ? 300 : 0;
}
