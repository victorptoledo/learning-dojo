import type { AuditLog, SalesTeamMail } from "./outbox.ts";
import { standard } from "./pricingSteps.ts";
import type { Quote } from "./quote.ts";
import { QuoteEngine } from "./quoteEngine.ts";
import { quoteRequest } from "./quoteRequest.ts";

/** The old API, kept for its callers: builds a request and wires the audit log and the sales mail as listeners. */
export class QuoteService {
  private readonly engine = new QuoteEngine(standard());

  constructor(audit: AuditLog, mail: SalesTeamMail) {
    this.engine.subscribe((request, quote) => audit.record(`${request.customer} ${request.product} x${request.quantity} = ${quote.cents}`));
    this.engine.subscribe((request, quote) => {
      if (quote.cents > 100_000) {
        mail.send(`Big quote for ${request.customer}: ${quote.cents}`);
      }
    });
  }

  quote(customer: string, product: string, quantity: number, unitCents: number,
        vip: boolean, coupon: string | null, express: boolean): Quote {
    return this.engine.quote(quoteRequest({ customer, product, quantity, unitCents, vip, coupon, express }));
  }
}
