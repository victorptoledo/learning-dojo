/** The billing domain: tenants, invoices, the card processor and the clock. Written for you. */
import { createHash, randomBytes } from "node:crypto";
import { setTimeout as sleep } from "node:timers/promises";

/** The current time, which the tests can move forward. */
export class Ticker {
  #now = Date.parse("2026-06-01T09:00:00Z");

  now(): Date {
    return new Date(this.#now);
  }

  advance(milliseconds: number): void {
    this.#now += milliseconds;
  }
}

/** An invoice, as the domain keeps it. */
export interface Invoice {
  readonly id: number;
  readonly tenant: string;
  readonly customer: string;
  /** Money in minor units, with its currency. */
  readonly amountCents: number;
  readonly currency: string;
  /** A calendar day, such as "2026-06-30": no time, and no zone. */
  readonly dueDate: string;
  /** The instant it was issued. */
  readonly issuedAt: Date;
  readonly status: "OPEN" | "PAID";
}

export type NewInvoice = Pick<Invoice, "customer" | "amountCents" | "currency" | "dueDate">;

/** True for a day that exists, such as "2026-06-30", and false for "2026-02-30". */
export function isDay(value: unknown): value is string {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  const midnight = new Date(`${value}T00:00:00Z`);
  return !Number.isNaN(midnight.getTime()) && midnight.toISOString().startsWith(value);
}

/**
 * The invoices of every tenant, ordered by id. Ids grow, so new invoices always come after the ones
 * that exist. The seeded tenant northwind has 5,000 invoices.
 */
export class InvoiceStore {
  readonly #invoices: Invoice[] = [];
  readonly #ticker: Ticker;

  constructor(ticker: Ticker) {
    this.#ticker = ticker;
    for (let i = 1; i <= 5000; i++) {
      this.add("northwind", { customer: `Customer ${i}`, amountCents: 1000 + i, currency: "EUR", dueDate: "2026-06-30" });
    }
    this.add("contoso", { customer: "Fabrikam", amountCents: 99_00, currency: "USD", dueDate: "2026-07-15" });
  }

  /** Stores a new open invoice issued now. */
  add(tenant: string, { customer, amountCents, currency, dueDate }: NewInvoice): Invoice {
    const id = this.#invoices.length + 1;
    const issuedAt = this.#ticker.now();
    const invoice: Invoice = { id, tenant, customer, amountCents, currency, dueDate, issuedAt, status: "OPEN" };
    this.#invoices.push(invoice);
    return invoice;
  }

  /** Any tenant's invoice with this id. */
  find(id: number): Invoice | undefined {
    return this.#invoices[id - 1];
  }

  /** Every invoice of the tenant, by id. */
  ofTenant(tenant: string): Invoice[] {
    return this.#invoices.filter((invoice) => invoice.tenant === tenant);
  }

  /** At most `limit` invoices of the tenant whose id is greater than `afterId`, by id. */
  ofTenantAfter(tenant: string, afterId: number, limit: number): Invoice[] {
    return this.#invoices
      .values()
      .drop(afterId)
      .filter((invoice) => invoice.tenant === tenant)
      .take(limit)
      .toArray();
  }

  save(invoice: Invoice): void {
    this.#invoices[invoice.id - 1] = invoice;
  }
}

export class GatewayUnavailable extends Error {
  constructor() {
    super("the card processor did not answer within 10 s");
  }
}

/** The card processor: slow, and every charge moves money, so the tests count them. */
export class PaymentGateway {
  charges = 0;
  /** The next charge fails with GatewayUnavailable, as if the provider were down. */
  failNext = false;
  /** The next charge fails with a plain Error, as if our own payments database had a bug. */
  breakNext = false;

  /** Charges the amount and resolves to the charge id. When it rejects, nothing was charged. */
  async charge({ id }: Invoice, _amountCents: number): Promise<string> {
    await sleep(20);
    if (this.failNext) {
      this.failNext = false;
      throw new GatewayUnavailable();
    }
    if (this.breakNext) {
      this.breakNext = false;
      const address = "postgresql://10.0.3.7:5432/payments user=billing_rw";
      throw new Error(`connection pool exhausted: ${address} (invoice ${id})`);
    }
    this.charges += 1;
    return `ch_${this.charges}`;
  }
}

const hash = (key: string) => createHash("sha256").update(key).digest("hex");

/**
 * The companies that bill their customers through this API, and their API keys, stored as SHA-256
 * hashes. Two are seeded for trying the API by hand; the tests register their own.
 */
export class Tenants {
  readonly #tenantByKeyHash = new Map([
    [hash("bk_test_northwind_try_me"), "northwind"],
    [hash("bk_test_contoso_try_me"), "contoso"],
  ]);

  /** Registers a tenant and returns its new API key. */
  register(tenant: string): string {
    const key = `bk_test_${randomBytes(16).toString("hex")}`;
    this.#tenantByKeyHash.set(hash(key), tenant);
    return key;
  }

  /** The tenant this key belongs to, or undefined for an unknown key. */
  authenticate(key: string): string | undefined {
    return this.#tenantByKeyHash.get(hash(key));
  }
}
