import type { Shipment, Shipping } from "../api/shipping.ts";

/** Picks a carrier by weight. */
export class ShippingService implements Shipping {
  readonly #shipments: Shipment[] = [];

  ship(orderId: string, weightGrams: number): Shipment {
    const shipment = quote(orderId, weightGrams);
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
