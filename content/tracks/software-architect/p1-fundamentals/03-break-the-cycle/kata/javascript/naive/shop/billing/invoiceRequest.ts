import { Order } from "../orders/order.ts";

/** What billing needs to write an invoice. */
export interface InvoiceRequest {
  readonly orderId: string;
  readonly customer: string;
  readonly netCents: number;
}

export function requestFor(order: Order): InvoiceRequest {
  const netCents = order.lines.reduce((sum, line) => sum + line.quantity * line.unitPriceCents, 0);
  return { orderId: order.id, customer: order.customer, netCents };
}
