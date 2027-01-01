/** Version 2: the new model, under its own path. Same customers, another representation. */
import { InvalidRequest, isEmail, type Customer, type NewCustomer } from "./customers.ts";

export interface Representation {
  readonly headers: Readonly<Record<"ETag", string>>;
  readonly body: Omit<Customer, "version">;
}

export function represent({ version, ...body }: Customer): Representation {
  return { headers: { ETag: `"v2-${version}"` }, body };
}

/** What version 2 clients send: `{ givenName, familyName, emails, phoneNumber?, country }`. */
export function parseSignup(value: unknown): NewCustomer {
  const { givenName, familyName, emails, phoneNumber, country } = (value ?? {}) as Record<string, unknown>;
  if (typeof givenName !== "string" || givenName.trim() === "") {
    throw new InvalidRequest("givenName must not be blank");
  }
  if (typeof familyName !== "string") throw new InvalidRequest("familyName must be there, even if it is empty");
  if (!isListOfEmails(emails)) throw new InvalidRequest("emails must have one valid address or more");
  if (typeof country !== "string" || !/^[A-Z]{2}$/.test(country)) {
    throw new InvalidRequest("country must be two uppercase letters");
  }
  return { givenName, familyName, emails, phoneNumber: typeof phoneNumber === "string" ? phoneNumber : null, country };
}

function isListOfEmails(value: unknown): value is [string, ...string[]] {
  return Array.isArray(value) && value.length > 0 && value.every(isEmail);
}
