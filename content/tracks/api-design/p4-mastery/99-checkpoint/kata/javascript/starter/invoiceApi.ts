/** Invoices, after last month's "cleanup" refactoring. */
import { tenantOf } from "./authentication.ts";
import { isDay, type Invoice, type InvoiceStore, type NewInvoice, type Tenants } from "./billing.ts";
import { HttpError, readJson, type Router } from "./http.ts";

const LISBON_OFFSET = 60 * 60 * 1000;

/** "Friendlier" money and dates for the dashboard (merged without review). */
const view = ({ id, customer, amountCents, currency, status, dueDate, issuedAt }: Invoice) => ({
  id,
  customer,
  amount: amountCents / 100,
  currency,
  status,
  dueDate: `${dueDate}T00:00:00`,
  issuedAt: new Date(issuedAt.getTime() + LISBON_OFFSET).toISOString().slice(0, 19),
});

function parseInvoice(body: unknown): NewInvoice {
  const { customer, amount, currency, dueDate } = Object(body);
  const valid =
    typeof customer === "string" &&
    customer.trim() !== "" &&
    typeof amount === "number" &&
    amount > 0 &&
    typeof currency === "string" &&
    /^[A-Z]{3}$/.test(currency) &&
    isDay(dueDate);
  if (!valid) throw new HttpError(400, "send a customer, a positive amount, a currency and a dueDate");
  return { customer, amountCents: Math.floor(amount * 100), currency, dueDate };
}

export function addInvoiceRoutes(router: Router, tenants: Tenants, store: InvoiceStore): void {
  router
    .on("GET", "/invoices", (request) => {
      const tenant = tenantOf(tenants, request);
      return { status: 200, body: { data: store.ofTenant(tenant).map(view) } };
    })
    .on("GET", "/invoices/:id", (request) => {
      tenantOf(tenants, request);
      const invoice = store.find(Number(request.params.id));
      if (!invoice) throw new HttpError(404, "not found");
      return { status: 200, body: view(invoice) };
    })
    .on("POST", "/invoices", (request) => {
      const invoice = store.add(tenantOf(tenants, request), parseInvoice(readJson(request)));
      return { status: 201, headers: { Location: `/invoices/${invoice.id}` }, body: view(invoice) };
    });
}
