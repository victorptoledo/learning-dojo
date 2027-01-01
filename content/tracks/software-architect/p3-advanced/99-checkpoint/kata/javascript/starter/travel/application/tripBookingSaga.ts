import { InMemoryTrips } from "../adapters/inMemoryTrips.ts";
import type { Leg } from "../domain/leg.ts";
import { Trip } from "../domain/trip.ts";
import type { CommandBus, SupplierReply } from "../messaging/suppliers.ts";

/** Books a flight, a hotel and a car, one after the other. */
export class TripBookingSaga {
  readonly #trips: InMemoryTrips;
  readonly #bus: CommandBus;

  constructor(trips: InMemoryTrips, bus: CommandBus) {
    this.#trips = trips;
    this.#bus = bus;
  }

  start(id: string, traveller: string, legs: Leg[]): void {
    this.#trips.save(new Trip(id, traveller, legs));
    this.#bus({ action: "reserve", tripId: id, leg: legs[0]! });
  }

  handle(reply: SupplierReply): void {
    const trip = this.#trips.find(reply.tripId);
    trip.apply(reply);
    // When a supplier refuses, the trip is cancelled. What about the legs already reserved?
    if (trip.status === "pending") {
      const leg = trip.legs[trip.legs.indexOf(reply.leg) + 1]!;
      this.#bus({ action: "reserve", tripId: trip.id, leg });
    }
  }
}
