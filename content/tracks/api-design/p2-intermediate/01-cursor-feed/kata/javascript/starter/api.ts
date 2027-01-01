import type { EventStore, ShopEvent } from "./events.ts";
import { Router } from "./http.ts";
import { toProblem } from "./problems.ts";

function newestFirst(a: ShopEvent, b: ShopEvent): number {
  return Date.parse(b.occurredAt) - Date.parse(a.occurredAt) || b.id - a.id;
}

/** GET /events, newest first. */
export function createApi(store: EventStore): Router {
  // TODO: replace the offset with an opaque cursor, and add the Link header.
  return new Router().onError(toProblem).on("GET", "/events", ({ url }) => {
    const type = url.searchParams.get("type");
    const offset = Number(url.searchParams.get("offset") ?? 0);
    const limit = Number(url.searchParams.get("limit") ?? 20);
    const matching = store
      .all()
      .filter((event) => type === null || event.type === type)
      .sort(newestFirst);
    const end = offset + limit;
    const nextCursor = end < matching.length ? String(end) : null;
    return { status: 200, body: { data: matching.slice(offset, end), nextCursor } };
  });
}
