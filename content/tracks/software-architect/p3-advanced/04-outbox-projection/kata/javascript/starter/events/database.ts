import type { OrderRow, OutboxMessage } from "./messages.ts";

/** The working copies of the tables inside one transaction. */
export interface Transaction {
  readonly orders: Map<string, OrderRow>;
  readonly outbox: OutboxMessage[];
}

/** A tiny transactional database with two tables. Do not change it. */
export class Database {
  #orders = new Map<string, OrderRow>();
  #outbox: OutboxMessage[] = [];

  /** Commits when the work returns normally; an exception throws every change away. */
  inTransaction(work: (tx: Transaction) => void): void {
    const tx = { orders: this.orders(), outbox: this.outbox() };
    work(tx);
    this.#orders = tx.orders;
    this.#outbox = tx.outbox;
  }

  /** A copy of the committed orders. */
  orders(): Map<string, OrderRow> {
    return new Map(this.#orders);
  }

  /** A copy of the committed outbox, oldest first. */
  outbox(): OutboxMessage[] {
    return [...this.#outbox];
  }
}
