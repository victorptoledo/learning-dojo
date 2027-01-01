export interface OrderConfirmation {
  readonly orderId: string;
  readonly goodsCents: number;
  readonly carrier: string;
  readonly shippingCents: number;
}

/** What orders publishes. */
export interface Orders {
  /** Places an order for these quantities by sku, and ships it. */
  place(orderId: string, quantities: ReadonlyMap<string, number>): OrderConfirmation;
}
