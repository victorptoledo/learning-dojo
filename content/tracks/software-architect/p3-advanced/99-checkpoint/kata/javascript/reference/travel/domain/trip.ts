import type { Leg, TripStatus } from "./leg.ts";
import type { TripEvent } from "./tripEvents.ts";
import type { TripId } from "./tripId.ts";

/** The aggregate root: a trip owns its reservations and decides what must be released. */
export class Trip {
  readonly #id: TripId;
  readonly #traveller: string;
  readonly #legs: readonly Leg[];
  readonly #confirmations = new Map<Leg, string>();
  #status: TripStatus = "pending";
  #events: TripEvent[] = [];

  constructor(id: TripId, traveller: string, legs: readonly Leg[]) {
    if (traveller.trim() === "") throw new RangeError("a traveller is required");
    if (legs.length === 0 || new Set(legs).size !== legs.length) {
      throw new RangeError("a trip needs at least one leg, and each leg at most once");
    }
    this.#id = id;
    this.#traveller = traveller;
    this.#legs = [...legs];
  }

  get id(): TripId {
    return this.#id;
  }

  get traveller(): string {
    return this.#traveller;
  }

  get status(): TripStatus {
    return this.#status;
  }

  get legs(): readonly Leg[] {
    return [...this.#legs];
  }

  confirmation(leg: Leg): string | undefined {
    return this.#confirmations.get(leg);
  }

  /** The leg to reserve next, while the trip is pending. */
  get nextLeg(): Leg | undefined {
    if (this.#status !== "pending") return undefined;
    return this.#legs.find((leg) => !this.#confirmations.has(leg));
  }

  reserved(leg: Leg, confirmation: string): void {
    this.#requirePending();
    if (leg !== this.nextLeg) throw new Error(`expected ${this.nextLeg}, got ${leg}`);
    if (confirmation.trim() === "") throw new RangeError("a confirmation is required");
    this.#confirmations.set(leg, confirmation);
    if (this.#confirmations.size === this.#legs.length) {
      this.#status = "confirmed";
      this.#events.push({ type: "TripConfirmed", tripId: this.#id });
    }
  }

  /** Cancels the trip and returns the legs to release, the latest reservation first. */
  cancel(reason: string): Leg[] {
    this.#requirePending();
    if (reason.trim() === "") throw new RangeError("a reason is required");
    this.#status = "cancelled";
    this.#events.push({ type: "TripCancelled", tripId: this.#id, reason });
    return [...this.#confirmations.keys()].reverse();
  }

  pullEvents(): TripEvent[] {
    const pulled = this.#events;
    this.#events = [];
    return pulled;
  }

  #requirePending(): void {
    if (this.#status !== "pending") throw new Error(`trip is ${this.#status}`);
  }
}
