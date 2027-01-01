import type { PaymentListener } from "../billing/paymentListener.ts";
import { OrderRepository } from "./orderRepository.ts";

/** Orders' side of the port: a paid invoice marks its order paid. */
export class MarkOrderPaid implements PaymentListener {
  readonly #orders: OrderRepository;

  constructor(orders: OrderRepository) {
    this.#orders = orders;
  }

  invoicePaid(orderId: string): void {
    this.#orders.get(orderId).markPaid();
  }
}
