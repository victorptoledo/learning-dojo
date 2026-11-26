import type { PricingStep } from "./pricingSteps.ts";
import type { Quote } from "./quote.ts";
import type { QuoteRequest } from "./quoteRequest.ts";

/** The observer: told about every quote the engine produces. */
export type QuoteListener = (request: QuoteRequest, quote: Quote) => void;

/** Returned by `subscribe`; closing it (or leaving its `using` block) stops the notifications. */
export interface Subscription extends Disposable {
  close(): void;
}

/** Runs the pricing steps in order and tells the listeners. Knows no rule and no listener by name. */
export class QuoteEngine {
  private readonly steps: readonly PricingStep[];
  private readonly listeners = new Set<QuoteListener>();
  private failed = 0;

  constructor(steps: readonly PricingStep[]) {
    this.steps = [...steps];
  }

  quote(request: QuoteRequest): Quote {
    const start: Quote = { customer: request.customer, cents: request.quantity * request.unitCents, adjustments: [] };
    const quote = this.steps.reduce((current, step) => step(request, current), start);
    for (const listener of [...this.listeners]) {
      try {
        listener(request, quote);
      } catch {
        this.failed++;
      }
    }
    return quote;
  }

  subscribe(listener: QuoteListener): Subscription {
    // A Set keeps one entry per listener function: wrap it so the same function can subscribe twice.
    const entry: QuoteListener = (request, quote) => listener(request, quote);
    this.listeners.add(entry);
    const close = () => void this.listeners.delete(entry);
    return { close, [Symbol.dispose]: close };
  }

  /** How many listener calls threw. A failing listener never breaks a quote or the others. */
  failedNotifications(): number {
    return this.failed;
  }
}
