/** `SUSPENDED` is new: clients of the first API version only know `ACTIVE` and `INACTIVE`. */
export type CustomerStatus = "ACTIVE" | "INACTIVE" | "SUSPENDED";

/**
 * The customer as the business models it now: split names, several emails (the first is the primary
 * one), a status that can also be `SUSPENDED`, and a country (ISO 3166 alpha-2, or null when
 * unknown). The version goes up on every change.
 */
export interface Customer {
  readonly id: number;
  readonly givenName: string;
  readonly familyName: string;
  readonly emails: readonly [string, ...string[]];
  readonly phoneNumber: string | null;
  readonly status: CustomerStatus;
  readonly country: string | null;
  readonly version: number;
}

/** What is needed for a new customer; the status is `ACTIVE` when you leave it out. */
export type NewCustomer = Omit<Customer, "id" | "version" | "status"> & Partial<Pick<Customer, "status">>;

export function isEmail(value: unknown): value is string {
  return typeof value === "string" && /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(value);
}

/** A request with a field that is missing or wrong. */
export class InvalidRequest extends Error {}

export class CustomerNotFound extends Error {
  constructor(id: string) {
    super(`customer ${id} does not exist`);
  }
}

/** The customers, in memory. Written for you. Seeded with customers 1 to 3. */
export class CustomerStore {
  readonly #customers: Customer[] = [];

  constructor() {
    this.create({
      givenName: "Ada",
      familyName: "Lovelace",
      emails: ["ada@example.com"],
      phoneNumber: "+44 20 7946 0001",
      country: "GB",
    });
    this.create({
      givenName: "Linus",
      familyName: "Torvalds",
      emails: ["linus@example.org", "lt@example.com"],
      phoneNumber: "+358 9 0000 0002",
      status: "INACTIVE",
      country: "FI",
    });
    this.create({
      givenName: "Grace",
      familyName: "Hopper",
      emails: ["grace@example.mil"],
      phoneNumber: null,
      status: "SUSPENDED",
      country: "US",
    });
  }

  /** The id is the text in the path. */
  get(id: string): Customer {
    const customer = this.#customers.find((known) => String(known.id) === id);
    if (!customer) throw new CustomerNotFound(id);
    return customer;
  }

  /** A new customer, version 1. */
  create(customer: NewCustomer): Customer {
    const created: Customer = { id: this.#customers.length + 1, status: "ACTIVE", ...customer, version: 1 };
    this.#customers.push(created);
    return created;
  }
}
