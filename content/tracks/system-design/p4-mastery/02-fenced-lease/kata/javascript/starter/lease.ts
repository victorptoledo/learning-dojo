/** `owner` may act until `expiresAt` (milliseconds), and stamps its writes with `token`. */
export interface Lease {
  readonly owner: string;
  readonly token: number;
  readonly expiresAt: number;
}

/** Thrown by the store when a write carries a token older than one it has already seen. */
export class StaleTokenError extends Error {
  override readonly name = "StaleTokenError";
}
