import type { Customer } from "./customer.ts";
import { type CustomerSpec, isSatisfiedBy } from "./customerSpec.ts";

/**
 * Naive: findAll and count use the specs, but the old finders were left as they were, each
 * repeating the conditions. The structure tests must catch it.
 */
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
    const found: Customer[] = [];
    for (const customer of this.customers) {
      if (customer.active) found.push(customer);
    }
    return found;
  }

  findActiveInCountry(country: string): Customer[] {
    const found: Customer[] = [];
    for (const customer of this.customers) {
      if (customer.active && customer.country === country) found.push(customer);
    }
    return found;
  }

  findLoyalInCountry(country: string, minOrders: number): Customer[] {
    const found: Customer[] = [];
    for (const customer of this.customers) {
      if (customer.active && customer.country === country && customer.orders >= minOrders) found.push(customer);
    }
    return found;
  }

  findDormant(): Customer[] {
    const found: Customer[] = [];
    for (const customer of this.customers) {
      if (!customer.active || customer.orders < 1) found.push(customer);
    }
    return found;
  }

  countActiveOutside(country: string): number {
    let count = 0;
    for (const customer of this.customers) {
      if (customer.active && customer.country !== country) count++;
    }
    return count;
  }
}
