import type { Cidr } from "./cidr.ts";
import type { ClientInfo } from "./models.ts";

/** Who sent a request, believing the X-Forwarded headers only when they come from a trusted proxy. */
export function resolve(remoteAddr: string, headers: Headers, trusted: readonly Cidr[]): ClientInfo {
  throw new Error(`todo find the client behind ${remoteAddr}: ${headers}, ${trusted}`);
}
