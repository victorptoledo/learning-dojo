import type { Check, Permission } from "./check.ts";

/** The longest life of a key, in milliseconds. */
export const MAX_TTL = 60 * 60 * 1000;

/** Issues and checks signed URLs that open one object, for a short time and up to a size. */
export class ValetKeys {
  constructor(secret: Uint8Array, now: () => number) {
    throw new Error("todo valet keys");
  }

  /** A signed URL for one object; `ttl` is in milliseconds. */
  issue(objectKey: string, permission: Permission, ttl: number, maxBytes: number): string {
    throw new Error("todo issue");
  }

  /** The first check that fails, or "ok". */
  verify(url: string, needed: Permission, contentLength: number): Check {
    throw new Error("todo verify");
  }
}
