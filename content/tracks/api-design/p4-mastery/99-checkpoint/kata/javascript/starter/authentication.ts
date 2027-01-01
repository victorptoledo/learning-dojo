import { Tenants } from "./billing.ts";
import type { ApiRequest } from "./http.ts";

/** The key is missing or unknown; problems.ts answers it. */
export class Unauthorized extends Error {}

/**
 * The tenant of a request, from "Authorization: Bearer <key>". Written for you and correct: every
 * handler calls it first.
 */
export function tenantOf(tenants: Tenants, { headers }: ApiRequest): string {
  const [, key] = /^Bearer (\S+)$/.exec(headers.authorization ?? "") ?? [];
  const tenant = key === undefined ? undefined : tenants.authenticate(key);
  if (tenant === undefined) throw new Unauthorized();
  return tenant;
}
