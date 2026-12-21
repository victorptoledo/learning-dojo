// Visit analytics for Node.js 24: no Temporal, no Map.getOrInsert, no Uint8Array base64.

export interface Visit {
  visitor: string;
  at: number; // milliseconds since the epoch
}

const DAY_MS = 24 * 60 * 60 * 1000;

function parseDay(day: string): Date {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(day)) {
    throw new RangeError(`not a day: ${day}`);
  }
  const date = new Date(`${day}T00:00:00Z`);
  if (Number.isNaN(date.getTime()) || date.toISOString().slice(0, 10) !== day) {
    throw new RangeError(`not a day: ${day}`);
  }
  return date;
}

export function addDays(day: string, days: number): string {
  const date = parseDay(day);
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}

export function daysBetween(from: string, to: string): number {
  return Math.round((parseDay(to).getTime() - parseDay(from).getTime()) / DAY_MS);
}

export function dayOf(timestamp: number): string {
  return new Date(timestamp).toISOString().slice(0, 10);
}

export function bucketByDay(visits: Iterable<Visit>): Map<string, Visit[]> {
  const buckets = new Map<string, Visit[]>();
  for (const visit of visits) {
    const day = dayOf(visit.at);
    let list = buckets.get(day);
    if (list === undefined) {
      list = [];
      buckets.set(day, list);
    }
    list.push(visit);
  }
  return buckets;
}

export function encodeVisitor(bytes: Uint8Array): string {
  return Buffer.from(bytes).toString("base64url");
}

export function decodeVisitor(text: string): Uint8Array {
  if (!/^[A-Za-z0-9_-]*$/.test(text)) {
    throw new RangeError("not base64url");
  }
  return new Uint8Array(Buffer.from(text, "base64url"));
}
