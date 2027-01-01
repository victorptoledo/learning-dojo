import type { Database } from "./database.ts";
import type { EntryView } from "./models.ts";
import { badRequest } from "./problems.ts";

const ORDER_BY: ReadonlyMap<string, string> = new Map([
  ["bookedOn", "booked_on"],
  ["-bookedOn", "booked_on desc"],
  ["amount", "amount"],
  ["-amount", "amount desc"],
]);

/** Searches the statement entries of an account. */
export class EntrySearch {
  readonly #database: Database;

  constructor(database: Database) {
    this.#database = database;
  }

  /** Up to `size` entries whose description contains `q`, in the order of `sort`. */
  find(accountId: number, q: string, sort: string, size: number): EntryView[] {
    const orderBy = ORDER_BY.get(sort);
    if (orderBy === undefined) throw badRequest(`sort must be one of ${[...ORDER_BY.keys()].join(", ")}`);
    if (!Number.isInteger(size) || size < 1 || size > 100) throw badRequest("size must be from 1 to 100");
    // A % or _ in q is a character to find, not a wildcard.
    const pattern = `%${q.replace(/[\\%_]/g, "\\$&")}%`;
    return this.#database.sql
      .prepare(
        `select id, booked_on as bookedOn, description, amount from entries
         where account_id = ? and lower(description) like lower(?) escape '\\'
         order by ${orderBy}, id limit ?`,
      )
      .all(accountId, pattern, size) as unknown as EntryView[];
  }
}
