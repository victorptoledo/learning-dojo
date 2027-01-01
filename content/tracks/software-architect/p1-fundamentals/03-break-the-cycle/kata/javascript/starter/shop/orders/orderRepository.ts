import { Order } from "./order.ts";

/** An in-memory store of orders. */
export class OrderRepository {
  readonly #orders = new Map<string, Order>();

  save(order: Order): void {
    this.#orders.set(order.id, order);
  }

  has(id: string): boolean {
    return this.#orders.has(id);
  }

  /** The order with this id; a RangeError when there is none. */
  get(id: string): Order {
    const order = this.#orders.get(id);
    if (!order) throw new RangeError(`unknown order ${id}`);
    return order;
  }
}
