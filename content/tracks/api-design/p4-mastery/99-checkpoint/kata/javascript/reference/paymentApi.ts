/** Paying an invoice, safe to retry: one charge per invoice, whatever the network does. */
import { tenantOf } from "./authentication.ts";
import type { Invoice, InvoiceStore, PaymentGateway, Tenants } from "./billing.ts";
import { HttpError, readJson, type Reply, type Router } from "./http.ts";
import { ownedInvoice } from "./invoiceApi.ts";
import { ClientMistake } from "./problems.ts";

interface Payment {
  readonly id: string;
  readonly invoiceId: number;
  readonly amountCents: number;
  readonly currency: string;
  readonly chargeId: string;
}

interface PaymentOrder {
  readonly tenant: string;
  readonly invoiceId: string;
  readonly key: string;
  readonly amountCents: number;
}

function parseAmount(body: unknown): number {
  const { amountCents } = Object(body);
  if (!Number.isSafeInteger(amountCents)) throw new HttpError(400, "amountCents must be a whole number");
  return amountCents;
}

export function addPaymentRoutes(router: Router, tenants: Tenants, store: InvoiceStore, gateway: PaymentGateway): void {
  const payments = new Payments(store, gateway);

  router.on("POST", "/invoices/:invoiceId/payments", (request) => {
    const tenant = tenantOf(tenants, request);
    const key = request.headers["idempotency-key"]?.toString() ?? "";
    if (key.trim() === "") {
      const detail = "payments need an Idempotency-Key header, so that a retry cannot charge twice";
      throw new ClientMistake(400, "idempotency-key-missing", "Idempotency key missing", detail);
    }
    const { invoiceId } = request.params;
    return payments.pay({ tenant, invoiceId, key, amountCents: parseAmount(readJson(request)) });
  });
}

class Payments {
  readonly #store: InvoiceStore;
  readonly #gateway: PaymentGateway;
  /** Successful payments, by tenant and idempotency key. */
  readonly #byKey = new Map<string, Payment>();
  #last: Promise<unknown> = Promise.resolve();
  #count = 0;

  constructor(store: InvoiceStore, gateway: PaymentGateway) {
    this.#store = store;
    this.#gateway = gateway;
  }

  /** One payment at a time: each waits for the one before, whether it succeeds or fails. */
  pay(order: PaymentOrder): Promise<Reply> {
    const reply = this.#last.then(() => this.#payNow(order));
    this.#last = reply.catch(() => {});
    return reply;
  }

  async #payNow({ tenant, invoiceId, key, amountCents }: PaymentOrder): Promise<Reply> {
    const scoped = JSON.stringify([tenant, key]);
    const known = this.#byKey.get(scoped);
    if (known && (String(known.invoiceId) !== invoiceId || known.amountCents !== amountCents)) {
      const detail = "this Idempotency-Key was already used for a different payment";
      throw new ClientMistake(422, "idempotency-key-reused", "Idempotency key reused", detail);
    }
    // The charge may throw, and then the key stays free.
    const payment = known ?? (await this.#charge(ownedInvoice(this.#store, tenant, invoiceId), amountCents));
    this.#byKey.set(scoped, payment);
    const location = { Location: `/invoices/${invoiceId}/payments/${payment.id}` };
    return { status: 201, headers: known ? { ...location, "Idempotent-Replayed": "true" } : location, body: payment };
  }

  async #charge(invoice: Invoice, amountCents: number): Promise<Payment> {
    if (invoice.status === "PAID") {
      const detail = `invoice ${invoice.id} is already paid`;
      throw new ClientMistake(409, "invoice-already-paid", "Invoice already paid", detail);
    }
    if (amountCents !== invoice.amountCents) {
      const detail = `the payment must be for the invoice's amount, ${invoice.amountCents} cents`;
      throw new ClientMistake(422, "amount-mismatch", "Amount mismatch", detail);
    }
    const chargeId = await this.#gateway.charge(invoice, amountCents);
    this.#store.save({ ...invoice, status: "PAID" });
    this.#count += 1;
    return { id: `pay_${this.#count}`, invoiceId: invoice.id, amountCents, currency: invoice.currency, chargeId };
  }
}
