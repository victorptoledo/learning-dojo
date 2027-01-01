import { LegacyDataError, type Order, type OrderStatus } from "./models.ts";

const STATUSES: ReadonlyMap<string, OrderStatus> = new Map([
  ["A", "OPEN"],
  ["C", "CLOSED"],
  ["X", "CANCELLED"],
]);

/** A record of the legacy system: its fields by name. */
export type LegacyRecord = Readonly<Record<string, string | undefined>>;

/** The legacy record as an `Order`. The legacy codes, padding and number formats stop here. */
export function translateOrder(record: LegacyRecord): Order {
  const code = required(record, "STAT_CD");
  const status = STATUSES.get(code);
  if (status === undefined) throw new LegacyDataError(`STAT_CD has an unknown code: ${code}`);
  const amount = record.AMT ?? "";
  if (!/^\d{9}-?$/.test(amount)) throw new LegacyDataError(`AMT is not nine digits of cents: ${amount}`);
  const cents = Number(amount.slice(0, 9));
  return {
    id: required(record, "ORD_ID"),
    customer: required(record, "CUST_NM"),
    status,
    totalCents: amount.endsWith("-") ? 0 - cents : cents,
  };
}

function required(record: LegacyRecord, field: string): string {
  const value = record[field]?.trim();
  if (!value) throw new LegacyDataError(`${field} is missing or blank`);
  return value;
}
