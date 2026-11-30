import type { Customer } from "./customer.ts";

/**
 * Customers kept in memory. Every question the business asks became one more finder, each
 * repeating the same conditions in a slightly different combination.
 */
export class CustomerRepository {
  private readonly customers: readonly Customer[];

  constructor(customers: readonly Customer[]) {
    this.customers = [...customers];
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
