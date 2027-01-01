import type { Orders } from "./orders.ts";

/** Copies customer_name into customer for the rows from before the migration. */
export class OrderBackfill {
  readonly orders: Orders;

  constructor(orders: Orders) {
    this.orders = orders;
  }

  /** Fills up to `batchSize` rows, lowest ids first, and returns how many it changed. */
  runBatch(batchSize: number): number {
    const update = this.orders.sql.prepare(
      `update orders set customer = customer_name
       where id in (select id from orders where customer is null order by id limit ?)`,
    );
    return Number(update.run(batchSize).changes);
  }

  /** How many rows still have no customer: the contract step waits for zero. */
  remaining(): number {
    const row = this.orders.sql.prepare("select count(*) as rows from orders where customer is null").get();
    return Number(row?.["rows"]);
  }
}
