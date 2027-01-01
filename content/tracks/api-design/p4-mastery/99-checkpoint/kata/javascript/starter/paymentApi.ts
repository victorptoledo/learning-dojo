/** Paying an invoice. The mobile app retries this call when the network is slow. */
import { tenantOf } from "./authentication.ts";
import type { InvoiceStore, PaymentGateway, Tenants } from "./billing.ts";
import { HttpError, readJson, type Router } from "./http.ts";

interface Payment {
  readonly id: string;
  readonly invoiceId: number;
  readonly amountCents: number;
  readonly currency: string;
  readonly chargeId: string;
}

function parseAmount(body: unknown): number {
  const { amountCents } = Object(body);
  if (!Number.isSafeInteger(amountCents)) throw new HttpError(400, "amountCents must be a whole number");
  return amountCents;
}

export function addPaymentRoutes(router: Router, tenants: Tenants, store: InvoiceStore, gateway: PaymentGateway): void {
  let payments = 0;

  router.on("POST", "/invoices/:invoiceId/payments", async (request) => {
    tenantOf(tenants, request);
    const invoice = store.find(Number(request.params.invoiceId));
    if (!invoice) throw new HttpError(404, "not found");
    const amountCents = parseAmount(readJson(request));
    const chargeId = await gateway.charge(invoice, amountCents);
    store.save({ ...invoice, status: "PAID" });
    const id = `pay_${++payments}`;
    const payment: Payment = { id, invoiceId: invoice.id, amountCents, currency: invoice.currency, chargeId };
    return { status: 201, headers: { Location: `/invoices/${invoice.id}/payments/${id}` }, body: payment };
  });
}
