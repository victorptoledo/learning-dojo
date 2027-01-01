import { Trip } from "../domain/trip.ts";
import type { TripId } from "../domain/tripId.ts";
import type { Trips } from "../domain/trips.ts";

export class InMemoryTrips implements Trips {
  readonly #trips = new Map<TripId, Trip>();

  save(trip: Trip): void {
    this.#trips.set(trip.id, trip);
  }

  find(id: TripId): Trip | undefined {
    return this.#trips.get(id);
  }
}
