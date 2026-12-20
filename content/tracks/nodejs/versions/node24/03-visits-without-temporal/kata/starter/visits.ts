// Visit analytics for Node.js 24: no Temporal, no Map.getOrInsert, no Uint8Array base64.

export interface Visit {
  visitor: string;
  at: number; // milliseconds since the epoch
}

export function addDays(day: string, days: number): string {
  throw new Error("todo: write addDays");
}

export function daysBetween(from: string, to: string): number {
  throw new Error("todo: write daysBetween");
}

export function dayOf(timestamp: number): string {
  throw new Error("todo: write dayOf");
}

export function bucketByDay(visits: Iterable<Visit>): Map<string, Visit[]> {
  throw new Error("todo: write bucketByDay");
}

export function encodeVisitor(bytes: Uint8Array): string {
  throw new Error("todo: write encodeVisitor");
}

export function decodeVisitor(text: string): Uint8Array {
  throw new Error("todo: write decodeVisitor");
}
