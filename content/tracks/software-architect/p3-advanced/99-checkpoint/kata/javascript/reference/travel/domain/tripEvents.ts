import type { TripId } from "./tripId.ts";

/** What happened to a trip, for whoever listens. */
export type TripEvent =
  | { readonly type: "TripConfirmed"; readonly tripId: TripId }
  | { readonly type: "TripCancelled"; readonly tripId: TripId; readonly reason: string };
