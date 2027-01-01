import { readJson, Router } from "./http.ts";
import { InvalidParameter, ORDER_STATUSES, parseOrder, type Order, type OrderStatus, type OrderStore } from "./orders.ts";
import { toProblem } from "./problems.ts";

type Comparison = (a: Order, b: Order) => number;

const MAX_SIZE = 100;
const SORTABLE: ReadonlyMap<string, Comparison> = new Map<string, Comparison>([
  ["createdAt", (a, b) => Date.parse(a.createdAt) - Date.parse(b.createdAt)],
  ["id", (a, b) => a.id - b.id],
  ["totalCents", (a, b) => a.totalCents - b.totalCents],
]);

/** The orders collection, one order, and the cancellation of an order. */
export function createApi(store: OrderStore): Router {
  return new Router()
    .onError(toProblem)
    .on("GET", "/orders", ({ url }) => {
      const page = numberOf(url, "page", 1, Infinity);
      const size = numberOf(url, "size", 10, MAX_SIZE);
      const status = statusOf(url);
      const customer = url.searchParams.get("customer");
      const matching = store
        .all()
        .filter((order) => status === null || order.status === status)
        .filter((order) => customer === null || order.customer === customer)
        .sort(comparisonOf(url.searchParams.get("sort") ?? "id"));
      const totalPages = Math.ceil(matching.length / size);
      const items = matching.slice((page - 1) * size, page * size);
      return {
        status: 200,
        headers: { Link: links(url, page, totalPages) },
        body: { items, page, size, totalItems: matching.length, totalPages },
      };
    })
    .on("GET", "/orders/:id", ({ params }) => ({ status: 200, body: store.find(Number(params.id)) }))
    .on("POST", "/orders", (request) => {
      const order = store.place(parseOrder(readJson(request)));
      return { status: 201, headers: { Location: new URL(`/orders/${order.id}`, request.url).href }, body: order };
    })
    .on("POST", "/orders/:id/cancellation", ({ params }) => ({ status: 200, body: store.cancel(Number(params.id)) }));
}

function numberOf(url: URL, name: string, fallback: number, max: number): number {
  const value = Number(url.searchParams.get(name) ?? fallback);
  if (!Number.isInteger(value) || value < 1 || value > max) {
    const allowed = max === Infinity ? "at least 1" : `between 1 and ${max}`;
    throw new InvalidParameter(name, `${name} must be a whole number, ${allowed}`);
  }
  return value;
}

function statusOf(url: URL): OrderStatus | null {
  const text = url.searchParams.get("status");
  if (text === null) return null;
  const status = ORDER_STATUSES.find((known) => known === text);
  if (!status) throw new InvalidParameter("status", `status '${text}' is not one of ${ORDER_STATUSES.join(", ")}`);
  return status;
}

/** `totalCents,-id` is ascending total, then descending id. */
function comparisonOf(sort: string): Comparison {
  const comparisons = [...sort.split(","), "id"].map((key): Comparison => {
    const field = key.replace(/^-/, "");
    const compare = SORTABLE.get(field);
    if (!compare) {
      throw new InvalidParameter("sort", `sort field '${field}' is not one of ${[...SORTABLE.keys()].join(", ")}`);
    }
    return key.startsWith("-") ? (a, b) => compare(b, a) : compare;
  });
  return (a, b) => {
    for (const compare of comparisons) {
      const result = compare(a, b);
      if (result !== 0) return result;
    }
    return 0;
  };
}

function links(url: URL, page: number, totalPages: number): string {
  const last = Math.max(totalPages, 1);
  const link = (number: number, rel: string) => {
    const target = new URL(url);
    target.searchParams.set("page", String(number));
    return `<${target.href}>; rel="${rel}"`;
  };
  return [
    link(1, "first"),
    ...(page > 1 ? [link(Math.min(page - 1, last), "prev")] : []),
    ...(page < totalPages ? [link(page + 1, "next")] : []),
    link(last, "last"),
  ].join(", ");
}
