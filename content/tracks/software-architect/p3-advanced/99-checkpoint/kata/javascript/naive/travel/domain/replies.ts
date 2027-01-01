import type { SupplierReply } from "../messaging/suppliers.ts";
import { Trip } from "./trip.ts";

/** Records a supplier's reservation on the trip. */
export function applyReply(trip: Trip, reply: SupplierReply): void {
  if (reply.reserved) trip.reserved(reply.leg, reply.detail);
}
