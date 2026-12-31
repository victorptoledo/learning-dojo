import { CrmClient } from "../../../legacy/crm.ts";

export type Standing = "good" | "suspended" | "closed";

/** A customer in booking's own words. */
export interface Customer {
  readonly id: string;
  readonly displayName: string;
  readonly standing: Standing;
  readonly creditLimitCents: number;
  readonly business: boolean;
}

/** Port: where booking finds its customers. */
export interface CustomerDirectory {
  find(customerId: string): Customer | undefined;
}

export function isKnown(crm: CrmClient, customerId: string): boolean {
  return crm.fetchCustomer(customerId) !== undefined;
}
