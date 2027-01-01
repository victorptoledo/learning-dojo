import { Database } from "./database.ts";
import type { Broker } from "./messages.ts";

/** Moves events from the outbox to the broker, at least once and in order. */
export class OutboxRelay {
  constructor(db: Database, broker: Broker) {
    void [db, broker]; // TODO: keep them
  }

  /** Publishes the unsent messages and returns how many were published. */
  relay(): number {
    throw new Error("TODO: relay the outbox");
  }
}
