import { PriceEngine } from "../legacy/priceEngine.ts";
import { Checkout } from "./checkout.ts";
import { LegacyPricing } from "./pricing/legacy.ts";
import { ModernPricing } from "./pricing/modern.ts";
import { StranglerPricing } from "./pricing/strangler.ts";
import { SalesReport } from "./reports.ts";

/** The composition root: the one place that knows every implementation. */
export interface Shop {
  readonly checkout: Checkout;
  readonly pricing: StranglerPricing;
  readonly report: SalesReport;
}

export function createShop(): Shop {
  const pricing = new StranglerPricing(new LegacyPricing(new PriceEngine()), new ModernPricing());
  return { checkout: new Checkout(pricing), pricing, report: new SalesReport() };
}
