/** A parcel to ship: its weight in grams, the destination country code and whether it is fragile. */
export interface Parcel {
  readonly grams: number;
  readonly country: string;
  readonly fragile: boolean;
}

export function parcel(grams: number, country: string, fragile = false): Parcel {
  if (grams <= 0) {
    throw new RangeError("a parcel weighs something");
  }
  return { grams, country, fragile };
}
