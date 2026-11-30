import type { AuditLog, SalesTeamMail } from "./outbox.ts";
import type { Quote } from "./quote.ts";

/**
 * Prices quotes. Seven positional parameters (two of them booleans that are easy to swap), the
 * pricing rules in one method in a fixed order, and the audit log and the sales mail called
 * directly at the end: a new rule or a new party interested in quotes means editing this class.
 */
export class QuoteService {
  private readonly audit: AuditLog;
  private readonly mail: SalesTeamMail;

  constructor(audit: AuditLog, mail: SalesTeamMail) {
    this.audit = audit;
    this.mail = mail;
  }

  quote(customer: string, product: string, quantity: number, unitCents: number,
        vip: boolean, coupon: string | null, express: boolean): Quote {
    if (customer.trim() === "") throw new RangeError("customer is required");
    if (product.trim() === "") throw new RangeError("product is required");
    if (quantity < 1) throw new RangeError("quantity must be at least 1");
    if (unitCents < 0) throw new RangeError("unit price cannot be negative");

    let cents = quantity * unitCents;
    const adjustments: string[] = [];
    if (quantity >= 10) {
      cents -= Math.floor((cents * 5) / 100);
      adjustments.push("bulk -5%");
    }
    if (vip) {
      cents -= Math.floor((cents * 10) / 100);
      adjustments.push("vip -10%");
    }
    if (coupon === "SAVE5") {
      cents = Math.max(0, cents - 500);
      adjustments.push("coupon SAVE5");
    }
    if (express) {
      cents += 1500;
      adjustments.push("express +15.00");
    }
    cents += Math.floor((cents * 23 + 50) / 100);
    adjustments.push("tax 23%");

    const quote: Quote = { customer, cents, adjustments };
    this.audit.record(`${customer} ${product} x${quantity} = ${cents}`);
    if (cents > 100_000) {
      this.mail.send(`Big quote for ${customer}: ${cents}`);
    }
    return quote;
  }
}
