// Visit analytics for Node.js 26: Temporal, Map.getOrInsertComputed and Uint8Array base64.

export interface Visit {
  visitor: string;
  at: number; // milliseconds since the epoch
}

function parseDay(day: string): Temporal.PlainDate {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(day)) {
    throw new RangeError(`not a day: ${day}`);
  }
  return Temporal.PlainDate.from(day, { overflow: "reject" });
}

export function addDays(day: string, days: number): string {
  return parseDay(day).add({ days }).toString();
}

export function daysBetween(from: string, to: string): number {
  return parseDay(from).until(parseDay(to)).days;
}

export function dayOf(timestamp: number): string {
  return Temporal.Instant.fromEpochMilliseconds(timestamp).toZonedDateTimeISO("UTC").toPlainDate().toString();
}

export function bucketByDay(visits: Iterable<Visit>): Map<string, Visit[]> {
  const buckets = new Map<string, Visit[]>();
  for (const visit of visits) {
    buckets.getOrInsertComputed(dayOf(visit.at), () => []).push(visit);
  }
  return buckets;
}

export function encodeVisitor(bytes: Uint8Array): string {
  return bytes.toBase64({ alphabet: "base64url", omitPadding: true });
}

export function decodeVisitor(text: string): Uint8Array {
  return Uint8Array.fromBase64(text, { alphabet: "base64url" });
}
