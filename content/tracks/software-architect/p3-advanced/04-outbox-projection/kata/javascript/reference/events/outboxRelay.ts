import { Database } from "./database.ts";
import type { Broker } from "./messages.ts";

/** Moves events from the outbox to the broker, at least once and in order. */
export class OutboxRelay {
  readonly #db: Database;
  readonly #broker: Broker;

  constructor(db: Database, broker: Broker) {
    this.#db = db;
    this.#broker = broker;
  }

  /** Publishes the unsent messages and returns how many were published. */
  relay(): number {
    let published = 0;
    for (const [position, message] of this.#db.outbox().entries()) {
      if (message.sent) continue;
      try {
        this.#broker.publish(message.event);
      } catch {
        break;
      }
      this.#db.inTransaction((tx) => {
        tx.outbox[position] = { ...message, sent: true };
      });
      published += 1;
    }
    return published;
  }
}
