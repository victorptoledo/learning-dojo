import type { MessageBroker } from "./broker.ts";
import type { Database } from "./database.ts";
import { isDead, markFailed, markPublished, type RelayResult } from "./orders.ts";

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
    return this.db.transaction(async (tables) => {
      const pending = tables.events().filter((event) => event.publishedAt === null && !isDead(event));
      let published = 0;
      for (const event of pending.slice(0, batchSize)) {
        const { eventId, type, payload } = event;
        try {
          await this.broker.publish({ eventId, type, payload });
        } catch {
          tables.saveEvent(markFailed(event));
          return { published, failed: true };
        }
        tables.saveEvent(markPublished(event, this.now()));
        published++;
      }
      return { published, failed: false };
    });
  }
}
