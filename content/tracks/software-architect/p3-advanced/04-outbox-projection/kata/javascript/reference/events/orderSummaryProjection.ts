import type { CustomerSummary, Event } from "./messages.ts";

/** A read model of open orders per customer, built from events, each applied once. */
export class OrderSummaryProjection {
  readonly #applied = new Set<string>();
  readonly #summaries = new Map<string, CustomerSummary>();

  apply(event: Event): void {
    if (this.#applied.has(event.id)) return;
    this.#applied.add(event.id);
    const { customerId, amountCents } = event;
    const sign = event.type === "OrderPlaced" ? 1 : -1;
    const { openOrders, openAmountCents } = this.summary(customerId);
    this.#summaries.set(customerId, {
      customerId,
      openOrders: openOrders + sign,
      openAmountCents: openAmountCents + sign * amountCents,
    });
  }

  summary(customerId: string): CustomerSummary {
    return this.#summaries.get(customerId) ?? { customerId, openOrders: 0, openAmountCents: 0 };
  }
}
