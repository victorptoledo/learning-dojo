import { CrmClient } from "../legacy/crm.ts";
import type { Billing } from "./billing/api/billing.ts";
import { BillingService } from "./billing/internal/billingService.ts";
import { CrmCustomerDirectory } from "./booking/acl/crmCustomerDirectory.ts";
import { BookingService } from "./booking/domain/bookingService.ts";

/** The wired rental. */
export interface Rentals {
  readonly booking: BookingService;
  readonly billing: Billing;
}

/** The composition root. */
export function createRentals(crm: CrmClient): Rentals {
  const billing = new BillingService();
  return { booking: new BookingService(new CrmCustomerDirectory(crm), billing), billing };
}
