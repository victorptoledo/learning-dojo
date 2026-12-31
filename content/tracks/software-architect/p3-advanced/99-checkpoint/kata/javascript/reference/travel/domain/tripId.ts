declare const brand: unique symbol;

export type TripId = string & { readonly [brand]: "TripId" };

export function tripId(value: string): TripId {
  if (value.trim() === "") throw new RangeError("a trip id is required");
  return value as TripId;
}
