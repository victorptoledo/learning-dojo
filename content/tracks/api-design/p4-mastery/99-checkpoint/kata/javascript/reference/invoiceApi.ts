/** Invoices: the v1 contract restored, each tenant's own invoices only, in bounded pages. */
import { tenantOf } from "./authentication.ts";
import { isDay, type Invoice, type InvoiceStore, type NewInvoice, type Tenants } from "./billing.ts";
import { HttpError, readJson, type Reply, type Router } from "./http.ts";
import { ClientMistake } from "./problems.ts";

const DEFAULT_LIMIT = 50;
const MAX_LIMIT = 200;

/** The wire format of version 1: money in cents, a calendar day, an instant in UTC. */
const view = ({ id, customer, amountCents, currency, status, dueDate, issuedAt }: Invoice) => ({
  id,
  customer,
  amountCents,
  currency,
  status,
  dueDate,
  // The contract has no fraction when it is zero.
  issuedAt: issuedAt.toISOString().replace(".000Z", "Z"),
});

function parseInvoice(body: unknown): NewInvoice {
  const { customer, amountCents, currency, dueDate } = Object(body);
  const valid =
    typeof customer === "string" &&
    customer.trim() !== "" &&
    Number.isSafeInteger(amountCents) &&
    amountCents > 0 &&
    typeof currency === "string" &&
    /^[A-Z]{3}$/.test(currency) &&
    isDay(dueDate);
  if (!valid) throw new HttpError(400, "send a customer, positive whole amountCents, a currency and a dueDate");
  return { customer, amountCents, currency, dueDate };
}

export function addInvoiceRoutes(router: Router, tenants: Tenants, store: InvoiceStore): void {
  router
    .on("GET", "/invoices", (request) => listInvoices(store, tenantOf(tenants, request), request.url))
    .on("GET", "/invoices/:id", (request) => {
      const invoice = ownedInvoice(store, tenantOf(tenants, request), request.params.id);
      return { status: 200, body: view(invoice) };
    })
    .on("POST", "/invoices", (request) => {
      const invoice = store.add(tenantOf(tenants, request), parseInvoice(readJson(request)));
      return { status: 201, headers: { Location: `/invoices/${invoice.id}` }, body: view(invoice) };
    });
}

function listInvoices(store: InvoiceStore, tenant: string, url: URL): Reply {
  const limit = Number(url.searchParams.get("limit") ?? DEFAULT_LIMIT);
  if (!Number.isInteger(limit) || limit < 1 || limit > MAX_LIMIT) {
    const detail = `limit must be between 1 and ${MAX_LIMIT}`;
    throw new ClientMistake(400, "invalid-parameter", "Invalid parameter", detail);
  }
  const cursor = url.searchParams.get("cursor");
  const found = store.ofTenantAfter(tenant, cursor === null ? 0 : decode(cursor), limit + 1);
  const page = found.slice(0, limit);
  const last = page.at(-1);
  if (found.length <= limit || !last) return { status: 200, body: { data: page.map(view), nextCursor: null } };
  const nextCursor = encode(last.id);
  const next = new URL(url);
  next.searchParams.set("cursor", nextCursor);
  return { status: 200, headers: { Link: `<${next}>; rel="next"` }, body: { data: page.map(view), nextCursor } };
}

/** The tenant's own invoice; another tenant's is as unknown as one that does not exist. */
export function ownedInvoice(store: InvoiceStore, tenant: string, id: string): Invoice {
  const invoice = store.find(Number(id));
  if (invoice?.tenant !== tenant) {
    throw new ClientMistake(404, "invoice-not-found", "Invoice not found", `no invoice ${id}`);
  }
  return invoice;
}

const encode = (lastId: number) => Buffer.from(`v1:${lastId}`).toString("base64url");

function decode(cursor: string): number {
  const [, lastId] = /^v1:(\d{1,15})$/.exec(Buffer.from(cursor, "base64url").toString()) ?? [];
  if (lastId === undefined) {
    const detail = "this cursor was not issued by this API; start again without one";
    throw new ClientMistake(400, "invalid-cursor", "Invalid cursor", detail);
  }
  return Number(lastId);
}
