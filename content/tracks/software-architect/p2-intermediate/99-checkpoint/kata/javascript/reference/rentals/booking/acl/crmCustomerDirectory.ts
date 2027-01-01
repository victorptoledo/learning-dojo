import { CrmClient } from "../../../legacy/crm.ts";
import type { Customer, CustomerDirectory, Standing } from "../domain/customer.ts";

const STANDINGS: Readonly<Record<string, Standing>> = { A: "good", S: "suspended", X: "closed" };

/** The anti-corruption layer: the only class that speaks the CRM's language. */
export class CrmCustomerDirectory implements CustomerDirectory {
  readonly #crm: CrmClient;

  constructor(crm: CrmClient) {
    this.#crm = crm;
  }

  find(customerId: string): Customer | undefined {
    const record = this.#crm.fetchCustomer(customerId);
    if (!record) return undefined;
    const { CUST_NM = "", STAT_CD = "", CRDT_LMT = "", SEG } = record;
    const standing = STANDINGS[STAT_CD];
    if (!standing) throw new Error(`unknown CRM status ${STAT_CD}`);
    return {
      id: customerId,
      displayName: displayName(CUST_NM),
      standing,
      creditLimitCents: Number(CRDT_LMT),
      business: SEG === "02",
    };
  }
}

/** "HOPPER, GRACE BREWSTER" becomes "Grace Brewster Hopper". */
function displayName(crmName: string): string {
  const [family = "", given = ""] = crmName.split(",");
  return `${given} ${family}`
    .split(" ")
    .filter((word) => word !== "")
    .map((word) => word.slice(0, 1).toUpperCase() + word.slice(1).toLowerCase())
    .join(" ");
}
