import { Database } from "./database.ts";

/** Places and cancels orders, writing each change and its event in one transaction. */
export class OrderService {
  readonly #db: Database;

  constructor(db: Database) {
    this.#db = db;
  }

  place(orderId: string, customerId: string, amountCents: number): void {
    if (!(amountCents >= 1)) throw new RangeError(`bad amount ${amountCents}`);
    this.#db.inTransaction((tx) => {
      if (tx.orders.has(orderId)) throw new RangeError(`duplicate order ${orderId}`);
      const order = { orderId, customerId, amountCents };
      tx.orders.set(orderId, { ...order, status: "placed" });
      tx.outbox.push({ event: { id: `evt-${orderId}-placed`, type: "OrderPlaced", ...order }, sent: false });
    });
  }

  cancel(orderId: string): void {
    this.#db.inTransaction((tx) => {
      const row = tx.orders.get(orderId);
      if (!row) throw new RangeError(`unknown order ${orderId}`);
      const { status, ...order } = row;
      if (status === "cancelled") throw new Error(`order already cancelled ${orderId}`);
      tx.orders.set(orderId, { ...order, status: "cancelled" });
      tx.outbox.push({ event: { id: `evt-${orderId}-cancelled`, type: "OrderCancelled", ...order }, sent: false });
    });
  }
}
