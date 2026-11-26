import type { Sale } from "./sale.ts";

/** Where sales come from. A test passes an object literal: `{ salesOn: (day) => [...] }`. */
export interface SaleSource {
  salesOn(day: string): readonly Sale[];
}
