import { InvalidCursor, type ShopEvent } from "./events.ts";

/** Where a page ended: the sort key of its last event, plus the filter it was issued for. */
export interface Cursor extends Pick<ShopEvent, "id" | "occurredAt"> {
  readonly type: string | null;
}

const FORMAT = /^v1\|([^|]+)\|(\d+)\|([^|]*)$/;

/** Clients see a cursor only as an opaque base64url string. */
export function encodeCursor({ occurredAt, id, type }: Cursor): string {
  return Buffer.from(["v1", occurredAt, id, type ?? ""].join("|")).toString("base64url");
}

export function decodeCursor(encoded: string, expectedType: string | null): Cursor {
  const [, occurredAt = "", id, type] = FORMAT.exec(Buffer.from(encoded, "base64url").toString()) ?? [];
  if (Number.isNaN(Date.parse(occurredAt))) throw new InvalidCursor("the cursor is not one this API issued");
  const cursor = { occurredAt, id: Number(id), type: type || null };
  if (cursor.type !== expectedType) throw new InvalidCursor("the cursor was issued for a different filter");
  return cursor;
}
