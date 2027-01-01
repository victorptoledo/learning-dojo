import type { Orders } from "./orders.ts";

/** Copies customer_name into customer for the rows from before the migration. */
export class OrderBackfill {
  readonly orders: Orders;

  constructor(orders: Orders) {
    this.orders = orders;
  }

  /** Fills up to `batchSize` rows, lowest ids first, and returns how many it changed. */
  runBatch(batchSize: number): number {
    throw new Error(`todo copy the old column into the new one for ${batchSize} rows`);
  }

  /** How many rows still have no customer: the contract step waits for zero. */
  remaining(): number {
    throw new Error("todo count the rows without a customer");
  }
}
