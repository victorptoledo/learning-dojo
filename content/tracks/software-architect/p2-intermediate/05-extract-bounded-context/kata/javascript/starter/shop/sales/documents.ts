/** What sales hands out. Do not change it. */
export interface Quote {
  readonly sku: string;
  readonly quantity: number;
  readonly totalCents: number;
}

export interface Order {
  readonly orderId: string;
  readonly sku: string;
  readonly quantity: number;
  readonly totalCents: number;
}
