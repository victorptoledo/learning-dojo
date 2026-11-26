// A question about customers, as data. The same spec is answered in memory by `isSatisfiedBy`
// and turned into SQL by `where` in customerQueries.ts.
import type { Customer } from "./customer.ts";

export type CustomerSpec =
  | { readonly kind: "active" }
  | { readonly kind: "inCountry"; readonly country: string }
  | { readonly kind: "minOrders"; readonly count: number }
  | { readonly kind: "and"; readonly left: CustomerSpec; readonly right: CustomerSpec }
  | { readonly kind: "or"; readonly left: CustomerSpec; readonly right: CustomerSpec }
  | { readonly kind: "not"; readonly spec: CustomerSpec };

export const active = (): CustomerSpec => Object.freeze({ kind: "active" });
export const inCountry = (country: string): CustomerSpec => Object.freeze({ kind: "inCountry", country });
/** Orders >= count. */
export const minOrders = (count: number): CustomerSpec => Object.freeze({ kind: "minOrders", count });
export const and = (left: CustomerSpec, right: CustomerSpec): CustomerSpec => Object.freeze({ kind: "and", left, right });
export const or = (left: CustomerSpec, right: CustomerSpec): CustomerSpec => Object.freeze({ kind: "or", left, right });
export const not = (spec: CustomerSpec): CustomerSpec => Object.freeze({ kind: "not", spec });

/** The in-memory interpreter. */
export function isSatisfiedBy(spec: CustomerSpec, customer: Customer): boolean {
  switch (spec.kind) {
    case "active":
      return customer.active;
    case "inCountry":
      return customer.country === spec.country;
    case "minOrders":
      return customer.orders >= spec.count;
    case "and":
      return isSatisfiedBy(spec.left, customer) && isSatisfiedBy(spec.right, customer);
    case "or":
      return isSatisfiedBy(spec.left, customer) || isSatisfiedBy(spec.right, customer);
    case "not":
      return !isSatisfiedBy(spec.spec, customer);
  }
}
