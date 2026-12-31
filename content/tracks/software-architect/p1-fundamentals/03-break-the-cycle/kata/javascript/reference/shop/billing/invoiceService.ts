import type { Invoice } from "./invoice.ts";
import type { InvoiceRequest } from "./invoiceRequest.ts";

/** Writes and keeps invoices. */
export class InvoiceService {
  readonly #invoices: Invoice[] = [];

  invoice(request: InvoiceRequest): Invoice {
    const invoice: Invoice = {
      id: `INV-${this.#invoices.length + 1}`,
      ...request,
      vatCents: Math.floor((request.netCents * 20 + 50) / 100),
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
