export const EVENT_TYPES = ["order.created", "order.paid", "order.shipped"] as const;

/** Something that happened in the shop. Events can arrive late, so ids and times disagree. */
export interface ShopEvent {
  readonly id: number;
  readonly type: string;
  readonly subject: string;
  /** An ISO 8601 time in UTC. */
  readonly occurredAt: string;
}

/** A cursor that cannot be decoded, was tampered with, or belongs to another query. */
export class InvalidCursor extends Error {}

export class InvalidParameter extends Error {
  readonly parameter: string;

  constructor(parameter: string, message: string) {
    super(message);
    this.parameter = parameter;
  }
}

/**
 * The event log, in memory. Written for you. Seeded with 50 events (ids 1 to 50) of three types;
 * their times are shuffled and some are equal, as with events that arrive late.
 */
export class EventStore {
  readonly #events: ShopEvent[] = [];

  constructor() {
    for (let i = 1; i <= 50; i++) {
      const minutes = Math.floor(((i * 7) % 50) / 2);
      this.#add(EVENT_TYPES[i % 3] ?? "", `order-${1000 + i}`, new Date(Date.UTC(2026, 4, 1, 8, minutes)));
    }
  }

  /** Every event, in insertion order. Ordering and paging are the API's job. */
  all(): ShopEvent[] {
    return [...this.#events];
  }

  /** A new event that happens now: it is the newest of all. */
  append(type: string, subject: string): ShopEvent {
    return this.#add(type, subject, new Date());
  }

  #add(type: string, subject: string, time: Date): ShopEvent {
    const event = { id: this.#events.length + 1, type, subject, occurredAt: time.toISOString() };
    this.#events.push(event);
    return event;
  }
}
