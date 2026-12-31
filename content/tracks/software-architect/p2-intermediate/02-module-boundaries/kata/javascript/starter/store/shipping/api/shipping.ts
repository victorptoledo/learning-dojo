export interface Shipment {
  readonly orderId: string;
  readonly carrier: "letter" | "parcel" | "freight";
  readonly costCents: number;
}

/** What shipping publishes. */
export interface Shipping {
  shipments(): Shipment[];
}
