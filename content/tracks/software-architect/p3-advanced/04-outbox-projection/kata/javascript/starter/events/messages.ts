// The rows and events of the kata. Do not change them.

export interface OrderRow {
  readonly orderId: string;
  readonly customerId: string;
  readonly amountCents: number;
  readonly status: "placed" | "cancelled";
}

/** An integration event. The id is unique per event. */
export interface Event {
  readonly id: string;
  readonly type: "OrderPlaced" | "OrderCancelled";
  readonly orderId: string;
  readonly customerId: string;
  readonly amountCents: number;
}

/** A row of the outbox table. */
export interface OutboxMessage {
  readonly event: Event;
  readonly sent: boolean;
}

/** A message broker. Publishing may throw when it is down. */
export interface Broker {
  publish(event: Event): void;
}

/** One row of the read model. */
export interface CustomerSummary {
  readonly customerId: string;
  readonly openOrders: number;
  readonly openAmountCents: number;
}
