import { Trip } from "../domain/trip.ts";

export class InMemoryTrips {
  readonly #trips = new Map<string, Trip>();

  save(trip: Trip): void {
    this.#trips.set(trip.id, trip);
  }

  find(id: string): Trip {
    const trip = this.#trips.get(id);
    if (!trip) throw new Error("oops");
    return trip;
  }
}
