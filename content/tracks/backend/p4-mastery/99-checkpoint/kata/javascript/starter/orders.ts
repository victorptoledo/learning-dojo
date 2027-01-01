/** The orders table: SQLite. Written for you. */
import { DatabaseSync } from "node:sqlite";
import type { CheckoutRequest, OrderStatus } from "./models.ts";

export interface Order {
  readonly id: number;
  /** The old column: the version in production still reads it. */
  readonly customerName: string;
  /** The new column: null in the rows from before the migration. */
  readonly customer: string | null;
  readonly status: OrderStatus;
  readonly reason: string | null;
}

export class Orders {
  /** Runs any SQL: `sql.prepare("...")` and then `.run(...)`, `.get(...)` or `.all(...)`. */
  readonly sql = new DatabaseSync(":memory:");

  constructor() {
    this.sql.exec(`
      create table orders (
        id integer primary key,
        customer_name text not null,
        customer text,
        sku text not null,
        quantity integer not null,
        total_cents integer not null,
        status text not null,
        reason text
      )`);
  }

  /** Gives the id of the new order. */
  add(request: CheckoutRequest, customerName: string, customer: string | null, status: OrderStatus): number {
    const { sku, quantity, totalCents } = request;
    const insert = this.sql.prepare(
      `insert into orders (customer_name, customer, sku, quantity, total_cents, status)
       values (?, ?, ?, ?, ?, ?)`,
    );
    return Number(insert.run(customerName, customer, sku, quantity, totalCents, status).lastInsertRowid);
  }

  find(id: number): Order | undefined {
    const select = this.sql.prepare(
      "select id, customer_name as customerName, customer, status, reason from orders where id = ?",
    );
    return select.get(id) as Order | undefined;
  }

  setStatus(id: number, status: OrderStatus, reason: string | null = null): void {
    this.sql.prepare("update orders set status = ?, reason = ? where id = ?").run(status, reason, id);
  }
}
