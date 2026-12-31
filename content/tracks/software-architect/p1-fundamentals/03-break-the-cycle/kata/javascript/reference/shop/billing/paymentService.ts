import { InvoiceService } from "./invoiceService.ts";
import type { PaymentListener } from "./paymentListener.ts";

/** Records payments of invoices. */
export class PaymentService {
  readonly #invoices: InvoiceService;
  readonly #listener: PaymentListener;
  readonly #paid = new Set<string>();

  constructor(invoices: InvoiceService, listener: PaymentListener) {
    this.#invoices = invoices;
    this.#listener = listener;
  }

  recordPayment(invoiceId: string, cents: number): void {
    const invoice = this.#invoices.find(invoiceId);
    if (!invoice) throw new RangeError(`unknown invoice ${invoiceId}`);
    if (cents !== invoice.netCents + invoice.vatCents) {
      throw new RangeError(`amount does not match invoice ${invoiceId}`);
    }
    if (this.#paid.has(invoiceId)) throw new Error(`invoice already paid: ${invoiceId}`);
    this.#paid.add(invoiceId);
    this.#listener.invoicePaid(invoice.orderId);
  }
}
