import type { Database } from "./database.ts";
import { OrderRefused, type NewOrder, type Order } from "./orders.ts";

/** Places orders and writes their events. */
export class OrderService {
  readonly db: Database;

  constructor(db: Database) {
    this.db = db;
  }

  /** Saves the order and its OrderPlaced event together, or neither. */
  async place(request: NewOrder): Promise<Order> {
    return this.db.transaction((tables) => {
      const order = tables.insertOrder(request);
      const { id: orderId, customer, totalCents } = order;
      tables.insertEvent("OrderPlaced", JSON.stringify({ orderId, customer, totalCents }));
      if (customer === "blocked") throw new OrderRefused(customer);
      return order;
    });
  }
}
