import type { OrderId } from "./ids.ts";
import { Order } from "./order.ts";

/** One repository per aggregate, keyed by the root's identity. */
export class OrderRepository {
  readonly #orders = new Map<OrderId, Order>();

  save(order: Order): void {
    this.#orders.set(order.id, order);
  }

  find(id: OrderId): Order | undefined {
    return this.#orders.get(id);
  }
}
