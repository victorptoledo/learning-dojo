import type { CustomerSummary, Event } from "./messages.ts";

/** A read model of open orders per customer, built from events, each applied once. */
export class OrderSummaryProjection {
  apply(event: Event): void {
    throw new Error(`TODO: apply ${event.id} once`);
  }

  summary(customerId: string): CustomerSummary {
    throw new Error(`TODO: read the summary of ${customerId}`);
  }
}
