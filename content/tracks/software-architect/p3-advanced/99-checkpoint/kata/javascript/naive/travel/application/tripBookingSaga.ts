import type { Leg } from "../domain/leg.ts";
import { Trip } from "../domain/trip.ts";
import type { TripEvent } from "../domain/tripEvents.ts";
import { type TripId, tripId } from "../domain/tripId.ts";
import type { Trips } from "../domain/trips.ts";
import type { CommandBus, DeadLetterChannel, SupplierReply } from "../messaging/suppliers.ts";

/**
 * The orchestrator: reserves the legs one by one, and when a supplier refuses or the traveller
 * cancels, releases what was reserved, latest first. Replies arrive at least once.
 */
export class TripBookingSaga {
  readonly #trips: Trips;
  readonly #bus: CommandBus;
  readonly #publish: (event: TripEvent) => void;
  readonly #deadLetters: DeadLetterChannel;
  readonly #processed = new Set<string>();

  constructor(
    trips: Trips,
    bus: CommandBus,
    publish: (event: TripEvent) => void,
    deadLetters: DeadLetterChannel,
  ) {
    this.#trips = trips;
    this.#bus = bus;
    this.#publish = publish;
    this.#deadLetters = deadLetters;
  }

  start(id: string, traveller: string, legs: readonly Leg[]): TripId {
    const newId = tripId(id);
    if (this.#trips.find(newId)) throw new RangeError(`trip exists: ${id}`);
    const trip = new Trip(newId, traveller, legs);
    this.#trips.save(trip);
    this.#reserveNext(trip);
    return newId;
  }

  cancel(id: string, reason: string): void {
    const trip = this.#trips.find(tripId(id));
    if (!trip) throw new RangeError(`unknown trip ${id}`);
    this.#cancel(trip, reason);
  }

  handle(reply: SupplierReply): void {
    if (this.#processed.has(reply.messageId)) return;
    this.#processed.add(reply.messageId);
    const trip = this.#trips.find(tripId(reply.tripId));
    if (!trip) return this.#deadLetters(reply, "unknown trip");
    switch (trip.status) {
      case "pending":
        return this.#onPending(trip, reply);
      case "cancelled":
        return this.#onCancelled(trip, reply);
      case "confirmed":
        return this.#deadLetters(reply, "trip is confirmed");
    }
  }

  #onPending(trip: Trip, reply: SupplierReply): void {
    if (reply.leg !== trip.nextLeg) {
      this.#deadLetters(reply, `unexpected reply for ${reply.leg}`);
    } else if (reply.reserved) {
      trip.reserved(reply.leg, reply.detail);
      this.#trips.save(trip);
      this.#reserveNext(trip);
      this.#publishEvents(trip);
    } else {
      this.#cancel(trip, `${reply.leg} refused: ${reply.detail}`);
    }
  }

  /** A reservation that arrives after the cancellation would be orphaned: release it. */
  #onCancelled(trip: Trip, reply: SupplierReply): void {
    if (reply.reserved && trip.confirmation(reply.leg) === undefined) {
      this.#bus({ action: "release", tripId: trip.id, leg: reply.leg });
    }
  }

  #cancel(trip: Trip, reason: string): void {
    const toRelease = trip.cancel(reason);
    this.#trips.save(trip);
    for (const leg of toRelease) this.#bus({ action: "release", tripId: trip.id, leg });
    this.#publishEvents(trip);
  }

  #reserveNext(trip: Trip): void {
    const leg = trip.nextLeg;
    if (leg) this.#bus({ action: "reserve", tripId: trip.id, leg });
  }

  #publishEvents(trip: Trip): void {
    for (const event of trip.pullEvents()) this.#publish(event);
  }
}
