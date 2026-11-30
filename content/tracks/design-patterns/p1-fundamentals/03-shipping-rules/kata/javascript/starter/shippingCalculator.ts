import type { Parcel } from "./parcel.ts";

/**
 * Prices a parcel for a shipping method. Every new carrier means another branch here, and the
 * rules of one method cannot be used or tested on their own.
 */
export class ShippingCalculator {
  quoteCents(method: string | null, parcel: Parcel): number {
    if (method === null) {
      throw new RangeError("unknown shipping method: null");
    }
    if (method === "standard") {
      let price = 499;
      if (parcel.grams > 2000) {
        const extraKilos = Math.ceil((parcel.grams - 2000) / 1000);
        price += extraKilos * 150;
      }
      if (parcel.country !== "PT") {
        price += 700;
      }
      if (parcel.fragile) {
        price += 300;
      }
      return price;
    } else if (method === "express") {
      const kilos = Math.ceil(parcel.grams / 1000);
      let price = 1299 + kilos * 250;
      if (parcel.country !== "PT") {
        price = price * 2;
      }
      if (parcel.fragile) {
        price += 300;
      }
      return price;
    } else if (method === "pickup") {
      if (parcel.grams > 10_000) {
        throw new RangeError("pickup points take parcels up to 10 kg");
      }
      if (parcel.country !== "PT") {
        throw new RangeError("pickup points exist only in PT");
      }
      return 199;
    } else if (method === "freight") {
      if (parcel.grams < 30_000) {
        throw new RangeError("freight starts at 30 kg");
      }
      return 4500 + Math.ceil(parcel.grams / 1000) * 80;
    }
    throw new RangeError(`unknown shipping method: ${method}`);
  }
}
