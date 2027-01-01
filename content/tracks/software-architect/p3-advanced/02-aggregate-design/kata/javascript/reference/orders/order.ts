import type { DomainEvent } from "./events.ts";
import type { CustomerId, OrderId } from "./ids.ts";
import { Money } from "./money.ts";
import type { OrderLine } from "./orderLine.ts";

export type OrderStatus = "draft" | "submitted" | "cancelled";

const MAX_LINES = 10;
const LIMIT_CENTS = 1_000_000;

/** The aggregate root: every change goes through a method that keeps the invariants. */
export class Order {
  readonly #id: OrderId;
  readonly #customerId: CustomerId;
  readonly #currency: string;
  #status: OrderStatus = "draft";
  #lines: OrderLine[] = [];
  #events: DomainEvent[] = [];

  constructor(id: OrderId, customer: CustomerId, currency: string) {
    this.#id = id;
    this.#customerId = customer;
    this.#currency = Money.zero(currency).currency;
  }

  get id(): OrderId {
    return this.#id;
  }

  get customerId(): CustomerId {
    return this.#customerId;
  }

  get currency(): string {
    return this.#currency;
  }

  get status(): OrderStatus {
    return this.#status;
  }

  get lines(): readonly OrderLine[] {
    return [...this.#lines];
  }

  get total(): Money {
    return this.#totalOf(this.#lines);
  }

  addLine(sku: string, quantity: number, unitPrice: Money): void {
    this.#requireDraft();
    if (!Number.isInteger(quantity) || quantity < 1 || unitPrice.currency !== this.#currency) {
      throw new RangeError(`bad line for ${sku}`);
    }
    const next = new Map(this.#lines.map((line) => [line.sku, line]));
    const old = next.get(sku);
    if (old && old.unitPrice.cents !== unitPrice.cents) throw new RangeError(`price changed for ${sku}`);
    if (!old && next.size === MAX_LINES) throw new Error("an order has at most 10 lines");
    next.set(sku, { sku, quantity: (old?.quantity ?? 0) + quantity, unitPrice });
    const lines = [...next.values()];
    if (this.#totalOf(lines).cents > LIMIT_CENTS) throw new Error("order total above limit");
    this.#lines = lines;
  }

  removeLine(sku: string): void {
    this.#requireDraft();
    const rest = this.#lines.filter((line) => line.sku !== sku);
    if (rest.length === this.#lines.length) throw new RangeError(`no line for ${sku}`);
    this.#lines = rest;
  }

  submit(): void {
    this.#requireDraft();
    if (this.#lines.length === 0) throw new Error("an empty order cannot be submitted");
    this.#status = "submitted";
    this.#events.push({ type: "OrderSubmitted", orderId: this.#id, customerId: this.#customerId, total: this.total });
  }

  cancel(reason: string): void {
    if (this.#status === "cancelled") throw new Error("order is cancelled");
    this.#status = "cancelled";
    this.#events.push({ type: "OrderCancelled", orderId: this.#id, reason });
  }

  pullEvents(): DomainEvent[] {
    const pulled = this.#events;
    this.#events = [];
    return pulled;
  }

  #requireDraft(): void {
    if (this.#status !== "draft") throw new Error(`order is ${this.#status}`);
  }

  #totalOf(lines: readonly OrderLine[]): Money {
    return lines.reduce((sum, { unitPrice, quantity }) => sum.plus(unitPrice.times(quantity)), Money.zero(this.#currency));
  }
}
