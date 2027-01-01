import type { Database } from "./database.ts";
import { DuplicateEvent } from "./orders.ts";

/** Creates one shipment per order, however often its event arrives. */
export class ShippingConsumer {
  readonly db: Database;

  constructor(db: Database) {
    this.db = db;
  }

  /** True when the event was processed now, false when there was nothing to do. */
  async handle(eventId: string, type: string, payload: string): Promise<boolean> {
    if (type !== "OrderPlaced") return false;
    const { orderId } = JSON.parse(payload) as { orderId?: unknown };
    if (typeof orderId !== "number") throw new Error(`no orderId in ${payload}`);
    try {
      await this.db.transaction((tables) => {
        tables.insertProcessed(eventId);
        tables.insertShipment(orderId);
      });
    } catch (error) {
      if (error instanceof DuplicateEvent) return false;
      throw error;
    }
    return true;
  }
}
