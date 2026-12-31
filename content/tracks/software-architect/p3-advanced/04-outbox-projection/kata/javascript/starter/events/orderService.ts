import { Database } from "./database.ts";
import type { Broker } from "./messages.ts";

/** Places and cancels orders. Today it writes to two systems and hopes. */
export class OrderService {
  readonly #db: Database;
  readonly #broker: Broker;

  constructor(db: Database, broker: Broker) {
    this.#db = db;
    this.#broker = broker;
  }

  place(orderId: string, customerId: string, amountCents: number): void {
    this.#db.inTransaction((tx) => {
      if (tx.orders.has(orderId)) throw new RangeError(`duplicate order ${orderId}`);
      tx.orders.set(orderId, { orderId, customerId, amountCents, status: "placed" });
      this.#broker.publish({ id: `evt-${orderId}-placed`, type: "OrderPlaced", orderId, customerId, amountCents });
      if (amountCents < 1) throw new RangeError(`bad amount ${amountCents}`);
    });
  }

  cancel(orderId: string): void {
    const row = this.#db.orders().get(orderId);
    if (!row) throw new RangeError(`unknown order ${orderId}`);
    this.#db.inTransaction((tx) => {
      tx.orders.set(orderId, { ...row, status: "cancelled" });
    });
    const { customerId, amountCents } = row;
    this.#broker.publish({ id: `evt-${orderId}-cancelled`, type: "OrderCancelled", orderId, customerId, amountCents });
  }
}
