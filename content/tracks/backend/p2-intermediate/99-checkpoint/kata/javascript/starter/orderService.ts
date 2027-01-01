import type { Database } from "./database.ts";
import type { NewOrder, Order } from "./orders.ts";

/** Places orders and writes their events. */
export class OrderService {
  readonly db: Database;

  constructor(db: Database) {
    this.db = db;
  }

  /** Saves the order and its OrderPlaced event together, or neither. */
  async place(request: NewOrder): Promise<Order> {
    throw new Error(`todo insert the order of ${request.customer} and its event in one transaction`);
  }
}
