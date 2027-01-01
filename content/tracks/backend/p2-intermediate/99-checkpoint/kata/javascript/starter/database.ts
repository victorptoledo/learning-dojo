/** A database in memory, with transactions. Written for you. */
import { randomUUID } from "node:crypto";
import { DuplicateEvent, type NewOrder, type Order, type OutboxEvent } from "./orders.ts";

/** What a transaction reads and writes. */
export class Tables {
  readonly #orders: Map<number, Order>;
  readonly #events: Map<number, OutboxEvent>;
  readonly #shipments: number[];
  readonly #processed: Set<string>;

  constructor(from?: Tables) {
    this.#orders = new Map(from ? from.#orders : []);
    this.#events = new Map(from ? from.#events : []);
    this.#shipments = from ? [...from.#shipments] : [];
    this.#processed = new Set(from ? from.#processed : []);
  }

  insertOrder({ customer, totalCents }: NewOrder): Order {
    const order = { id: this.#orders.size + 1, customer, totalCents };
    this.#orders.set(order.id, order);
    return order;
  }

  insertEvent(type: string, payload: string): OutboxEvent {
    const id = this.#events.size + 1;
    const event = { id, eventId: randomUUID(), type, payload, publishedAt: null, attempts: 0 };
    this.#events.set(id, event);
    return event;
  }

  /** Replaces the event with the same id. */
  saveEvent(event: OutboxEvent): void {
    this.#events.set(event.id, event);
  }

  insertShipment(orderId: number): void {
    this.#shipments.push(orderId);
  }

  /** Throws `DuplicateEvent` if the event id is already there. */
  insertProcessed(eventId: string): void {
    if (this.#processed.has(eventId)) throw new DuplicateEvent(eventId);
    this.#processed.add(eventId);
  }

  orders(): Order[] {
    return [...this.#orders.values()];
  }

  /** Every event of the outbox, in the order they were written. */
  events(): OutboxEvent[] {
    return [...this.#events.values()];
  }

  /** The order id of every shipment. */
  shipments(): number[] {
    return [...this.#shipments];
  }
}

export class Database {
  #committed = new Tables();
  #last: Promise<unknown> = Promise.resolve();

  /**
   * Commits what `work` wrote when it finishes, and keeps nothing of it when it throws.
   * Transactions run one at a time.
   */
  transaction<Result>(work: (tables: Tables) => Result | Promise<Result>): Promise<Result> {
    const result = this.#last.then(async () => {
      const tables = new Tables(this.#committed);
      const value = await work(tables);
      this.#committed = tables;
      return value;
    });
    this.#last = result.catch(() => undefined);
    return result;
  }
}
