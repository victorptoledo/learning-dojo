import type { Database } from "./database.ts";

/** Creates one shipment per order, however often its event arrives. */
export class ShippingConsumer {
  readonly db: Database;

  constructor(db: Database) {
    this.db = db;
  }

  /** True when the event was processed now, false when there was nothing to do. */
  async handle(eventId: string, type: string, payload: string): Promise<boolean> {
    throw new Error(`todo insert ${type} ${eventId} and the shipment of ${payload} in one transaction`);
  }
}
