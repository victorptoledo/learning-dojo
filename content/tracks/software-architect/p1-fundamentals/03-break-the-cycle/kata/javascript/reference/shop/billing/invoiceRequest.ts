/** What billing needs to write an invoice, in billing's own words. */
export interface InvoiceRequest {
  readonly orderId: string;
  readonly customer: string;
  readonly netCents: number;
}
