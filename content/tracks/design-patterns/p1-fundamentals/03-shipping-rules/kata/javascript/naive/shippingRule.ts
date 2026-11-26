import type { Parcel } from "./parcel.ts";

/**
 * One way of pricing a parcel: the strategy. A rule that cannot ship a parcel throws a
 * RangeError.
 */
export type ShippingRule = (parcel: Parcel) => number;

/** True when `rule` prices `parcel`; false when it refuses it with a RangeError. */
export function accepts(rule: ShippingRule, parcel: Parcel): boolean {
  try {
    rule(parcel);
    return true;
  } catch (error) {
    if (error instanceof RangeError) {
      return false;
    }
    throw error;
  }
}
