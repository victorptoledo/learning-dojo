import { Checkout } from "./checkout.ts";
import { SalesReport } from "./reports.ts";

/** The composition root: the one place that knows every implementation. */
export interface Shop {
  readonly checkout: Checkout;
  readonly report: SalesReport;
}

export function createShop(): Shop {
  return { checkout: new Checkout(), report: new SalesReport() };
}
