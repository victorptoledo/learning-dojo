import type { OrderRow } from "../infra/orderTable.ts";

/** One product in an order. */
export interface OrderLine {
  readonly sku: string;
  readonly quantity: number;
  readonly unitPriceCents: number;
}

/** An order in the currency the customer pays in. */
export interface Order {
  readonly id: string;
  readonly currency: string;
  readonly lines: readonly OrderLine[];
}

/** Checks the lines and builds an order. */
export function newOrder(id: string, currency: string, lines: readonly OrderLine[]): Order {
  if (lines.length === 0) throw new RangeError("an order needs at least one line");
  for (const line of lines) {
    if (line.quantity <= 0 || line.unitPriceCents < 0) throw new RangeError(`bad line for ${line.sku}`);
  }
  return { id, currency, lines: [...lines] };
}

export function totalCents(order: Order): number {
  return order.lines.reduce((sum, line) => sum + line.quantity * line.unitPriceCents, 0);
}

/** The row the order table stores. */
export function toRow(order: Order, totalEuroCents: number): OrderRow {
  return { id: order.id, lineCount: order.lines.length, totalEuroCents };
}
