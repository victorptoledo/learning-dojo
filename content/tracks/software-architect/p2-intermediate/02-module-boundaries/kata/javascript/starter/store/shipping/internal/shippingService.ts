import { OrderStore } from "../../orders/internal/orderStore.ts";
import type { Shipment, Shipping } from "../api/shipping.ts";

/** Picks a carrier by weight. */
export class ShippingService implements Shipping {
  readonly #orders: OrderStore;
  readonly #shipments: Shipment[] = [];

  constructor(orders: OrderStore) {
    this.#orders = orders;
  }

  ship(orderId: string): Shipment {
    const shipment = quote(orderId, this.#orders.weightOf(orderId));
    this.#shipments.push(shipment);
    return shipment;
  }

  shipments(): Shipment[] {
    return [...this.#shipments];
  }
}

function quote(orderId: string, weightGrams: number): Shipment {
  if (weightGrams <= 2000) return { orderId, carrier: "letter", costCents: 450 };
  if (weightGrams <= 20_000) return { orderId, carrier: "parcel", costCents: 900 };
  return { orderId, carrier: "freight", costCents: 4000 };
}
