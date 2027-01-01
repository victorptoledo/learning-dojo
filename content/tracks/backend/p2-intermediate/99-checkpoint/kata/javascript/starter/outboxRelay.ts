import type { MessageBroker } from "./broker.ts";
import type { Database } from "./database.ts";
import type { RelayResult } from "./orders.ts";

/** Publishes the events of the outbox. A scheduler would call it every second. */
export class OutboxRelay {
  readonly db: Database;
  readonly broker: MessageBroker;
  readonly now: () => Date;

  constructor(db: Database, broker: MessageBroker, now: () => Date) {
    this.db = db;
    this.broker = broker;
    this.now = now;
  }

  /** Publishes the next pending events in order, and stops at the first failure. */
  async publishPending(batchSize: number): Promise<RelayResult> {
    throw new Error(`todo publish up to ${batchSize} pending events in order`);
  }
}
