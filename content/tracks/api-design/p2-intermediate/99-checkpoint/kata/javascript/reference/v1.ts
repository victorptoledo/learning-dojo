/**
 * Version 1, frozen: the representation the mobile app knows, computed from the new model, and
 * marked deprecated with a sunset date and a link to its successor.
 */
import { InvalidRequest, isEmail, type Customer, type NewCustomer } from "./customers.ts";

/** What version 1 clients read. */
interface CustomerV1 {
  readonly id: number;
  readonly name: string;
  readonly email: string;
  readonly phone: string | null;
  readonly status: "ACTIVE" | "INACTIVE";
}

export interface Representation {
  readonly headers: Readonly<Record<"ETag" | "Deprecation" | "Sunset" | "Link", string>>;
  readonly body: CustomerV1;
}

export function represent(customer: Customer): Representation {
  const { id, givenName, familyName, emails, phoneNumber, status, version } = customer;
  return {
    headers: {
      ETag: `"v1-${version}"`,
      // RFC 9745: 2026-11-01T00:00:00Z as a structured-field date.
      Deprecation: "@1793491200",
      // RFC 8594: after this date version 1 may stop answering.
      Sunset: "Tue, 01 Jun 2027 00:00:00 GMT",
      Link: [
        `</v2/customers/${id}>; rel="successor-version"`,
        '<https://api.dojo.example/docs/migrate-to-v2>; rel="deprecation"',
      ].join(", "),
    },
    body: {
      id,
      name: `${givenName} ${familyName}`.trim(),
      email: emails[0],
      phone: phoneNumber,
      // Old clients have a closed enum: the new SUSPENDED is, for them, INACTIVE.
      status: status === "ACTIVE" ? "ACTIVE" : "INACTIVE",
    },
  };
}

/** What version 1 clients send: `{ name, email, phone? }`. */
export function parseSignup(value: unknown): NewCustomer {
  const { name, email, phone } = (value ?? {}) as Record<string, unknown>;
  if (typeof name !== "string" || name.trim() === "") throw new InvalidRequest("name must not be blank");
  if (!isEmail(email)) throw new InvalidRequest("email must be a valid address");
  const [givenName = "", ...rest] = name.trim().split(" ");
  const phoneNumber = typeof phone === "string" ? phone : null;
  return { givenName, familyName: rest.join(" ").trim(), emails: [email], phoneNumber, country: null };
}
