import { CrmClient } from "../legacy/crm.ts";
import { Ledger } from "./billing/internal/ledger.ts";
import { BookingService } from "./booking/domain/bookingService.ts";

/** The composition root. */
export function createRentals(crm: CrmClient): BookingService {
  return new BookingService(crm, new Ledger());
}
