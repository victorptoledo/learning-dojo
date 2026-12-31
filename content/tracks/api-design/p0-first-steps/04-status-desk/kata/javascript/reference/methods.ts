import type { Method } from "./messages.ts";

/** Whether the method asks for no change of state. */
export function isSafe(method: Method): boolean {
  return ["GET", "HEAD", "OPTIONS"].includes(method);
}

/** Whether sending the request twice has the same intended effect as sending it once. */
export function isIdempotent(method: Method): boolean {
  return !["POST", "PATCH"].includes(method);
}

/** Whether a client may resend the request after a timeout without asking anyone. */
export function mayRetry(method: Method, hasIdempotencyKey: boolean): boolean {
  return isIdempotent(method) || hasIdempotencyKey;
}
