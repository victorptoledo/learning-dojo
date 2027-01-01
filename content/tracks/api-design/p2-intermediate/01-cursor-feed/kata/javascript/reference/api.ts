import { decodeCursor, encodeCursor } from "./cursor.ts";
import { InvalidParameter, type EventStore, type ShopEvent } from "./events.ts";
import { Router, type Reply } from "./http.ts";
import { toProblem } from "./problems.ts";

type Position = Pick<ShopEvent, "id" | "occurredAt">;

function newestFirst(a: Position, b: Position): number {
  return Date.parse(b.occurredAt) - Date.parse(a.occurredAt) || b.id - a.id;
}

/** GET /events, newest first, paged with an opaque keyset cursor. */
export function createApi(store: EventStore): Router {
  return new Router().onError(toProblem).on("GET", "/events", ({ url }): Reply => {
    const type = url.searchParams.get("type");
    const cursor = url.searchParams.get("cursor");
    const limit = Number(url.searchParams.get("limit") ?? 20);
    if (!Number.isInteger(limit) || limit < 1 || limit > 100) {
      throw new InvalidParameter("limit", "limit must be a whole number between 1 and 100");
    }
    const after = cursor === null ? null : decodeCursor(cursor, type);
    const window = store
      .all()
      .filter((event) => type === null || event.type === type)
      .filter((event) => after === null || newestFirst(after, event) < 0)
      .sort(newestFirst)
      .slice(0, limit + 1); // one more than asked tells whether another page exists
    const data = window.slice(0, limit);
    const last = data.at(-1);
    if (window.length <= limit || !last) return { status: 200, body: { data, nextCursor: null } };
    const nextCursor = encodeCursor({ ...last, type });
    const next = new URL(url);
    next.searchParams.set("cursor", nextCursor);
    return { status: 200, headers: { Link: `<${next.href}>; rel="next"` }, body: { data, nextCursor } };
  });
}
