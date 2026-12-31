import { OrderRepository } from "../orders/orderRepository.ts";
import { InvoiceService } from "./invoiceService.ts";

/** Records payments of invoices. */
export class PaymentService {
  readonly #invoices: InvoiceService;
  readonly #orders: OrderRepository;
  readonly #paid = new Set<string>();

  constructor(invoices: InvoiceService, orders: OrderRepository) {
    this.#invoices = invoices;
    this.#orders = orders;
  }

  recordPayment(invoiceId: string, cents: number): void {
    const invoice = this.#invoices.find(invoiceId);
    if (!invoice) throw new RangeError(`unknown invoice ${invoiceId}`);
    if (cents !== invoice.netCents + invoice.vatCents) {
      throw new RangeError(`amount does not match invoice ${invoiceId}`);
    }
    if (this.#paid.has(invoiceId)) throw new Error(`invoice already paid: ${invoiceId}`);
    this.#paid.add(invoiceId);
    this.#orders.get(invoice.orderId).markPaid();
  }
}
