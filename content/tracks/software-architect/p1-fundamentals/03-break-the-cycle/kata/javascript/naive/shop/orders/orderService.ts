import { InvoiceService } from "../billing/invoiceService.ts";
import { Order, type OrderLine } from "./order.ts";
import { OrderRepository } from "./orderRepository.ts";

/** Places orders and has them invoiced. */
export class OrderService {
  readonly #orders: OrderRepository;
  readonly #invoices: InvoiceService;

  constructor(orders: OrderRepository, invoices: InvoiceService) {
    this.#orders = orders;
    this.#invoices = invoices;
  }

  place(id: string, customer: string, lines: readonly OrderLine[]): Order {
    if (this.#orders.has(id)) throw new RangeError(`duplicate order ${id}`);
    const order = new Order(id, customer, lines);
    this.#orders.save(order);
    const netCents = lines.reduce((sum, line) => sum + line.quantity * line.unitPriceCents, 0);
    const invoice = this.#invoices.invoice({ orderId: id, customer, netCents });
    order.markInvoiced(invoice.id);
    return order;
  }
}
