import { InvoiceService } from "./billing/invoiceService.ts";
import { PaymentService } from "./billing/paymentService.ts";
import { MarkOrderPaid } from "./orders/markOrderPaid.ts";
import { OrderRepository } from "./orders/orderRepository.ts";
import { OrderService } from "./orders/orderService.ts";

/** The wired shop. Do not change it. */
export interface Shop {
  readonly orders: OrderService;
  readonly payments: PaymentService;
  readonly orderRepository: OrderRepository;
  readonly invoices: InvoiceService;
}

/** The composition root. */
export function createShop(): Shop {
  const orderRepository = new OrderRepository();
  const invoices = new InvoiceService();
  const payments = new PaymentService(invoices, new MarkOrderPaid(orderRepository));
  return { orders: new OrderService(orderRepository, invoices), payments, orderRepository, invoices };
}
