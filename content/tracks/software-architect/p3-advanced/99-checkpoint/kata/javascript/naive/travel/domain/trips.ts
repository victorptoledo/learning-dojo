import { Trip } from "./trip.ts";
import type { TripId } from "./tripId.ts";

/** The repository port: one per aggregate. */
export interface Trips {
  save(trip: Trip): void;
  find(id: TripId): Trip | undefined;
}
