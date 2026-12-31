import type { SupplierReply } from "../messaging/suppliers.ts";
import type { Leg, TripStatus } from "./leg.ts";

/** A trip and its reservations. Anyone can change anything. */
export class Trip {
  id: string;
  traveller: string;
  legs: Leg[];
  confirmations = new Map<Leg, string>();
  status: TripStatus = "pending";

  constructor(id: string, traveller: string, legs: Leg[]) {
    this.id = id;
    this.traveller = traveller;
    this.legs = legs;
  }

  /** Records a supplier's reply straight on the trip. */
  apply(reply: SupplierReply): void {
    if (!reply.reserved) {
      this.status = "cancelled";
      return;
    }
    this.confirmations.set(reply.leg, reply.detail);
    if (this.confirmations.size === this.legs.length) this.status = "confirmed";
  }
}
