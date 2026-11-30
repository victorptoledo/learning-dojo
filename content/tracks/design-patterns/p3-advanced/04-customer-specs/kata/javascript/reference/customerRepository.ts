import type { Customer } from "./customer.ts";
import { active, and, type CustomerSpec, inCountry, isSatisfiedBy, minOrders, not, or } from "./customerSpec.ts";

/** Customers kept in memory, queried by specification. The old finders are one-line specs. */
export class CustomerRepository {
  private readonly customers: readonly Customer[];

  constructor(customers: readonly Customer[]) {
    this.customers = [...customers];
  }

  findAll(spec: CustomerSpec): Customer[] {
    return this.customers.filter((customer) => isSatisfiedBy(spec, customer));
  }

  count(spec: CustomerSpec): number {
    return this.findAll(spec).length;
  }

  findActive(): Customer[] {
    return this.findAll(active());
  }

  findActiveInCountry(country: string): Customer[] {
    return this.findAll(and(active(), inCountry(country)));
  }

  findLoyalInCountry(country: string, minimum: number): Customer[] {
    return this.findAll(and(and(active(), inCountry(country)), minOrders(minimum)));
  }

  findDormant(): Customer[] {
    return this.findAll(or(not(active()), not(minOrders(1))));
  }

  countActiveOutside(country: string): number {
    return this.count(and(active(), not(inCountry(country))));
  }
}
