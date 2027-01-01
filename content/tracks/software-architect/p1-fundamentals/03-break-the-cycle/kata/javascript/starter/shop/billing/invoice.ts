/** An invoice for one order. Do not change it. */
export interface Invoice {
  readonly id: string;
  readonly orderId: string;
  readonly customer: string;
  readonly netCents: number;
  readonly vatCents: number;
}
