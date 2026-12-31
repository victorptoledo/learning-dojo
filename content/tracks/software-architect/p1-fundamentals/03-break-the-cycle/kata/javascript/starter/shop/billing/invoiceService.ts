import { Order } from "../orders/order.ts";
import type { Invoice } from "./invoice.ts";

/** Writes and keeps invoices. */
export class InvoiceService {
  readonly #invoices: Invoice[] = [];

  invoiceFor(order: Order): Invoice {
    const netCents = order.lines.reduce((sum, line) => sum + line.quantity * line.unitPriceCents, 0);
    const vatCents = Math.floor((netCents * 20 + 50) / 100);
    const invoice: Invoice = {
      id: `INV-${this.#invoices.length + 1}`,
      orderId: order.id,
      customer: order.customer,
      netCents,
      vatCents,
    };
    this.#invoices.push(invoice);
    return invoice;
  }

  find(id: string): Invoice | undefined {
    return this.#invoices.find((invoice) => invoice.id === id);
  }

  all(): Invoice[] {
    return [...this.#invoices];
  }
}
