import type { Database } from "./database.ts";
import type { EntryView } from "./models.ts";

/** Searches the statement entries of an account. */
export class EntrySearch {
  readonly #database: Database;

  constructor(database: Database) {
    this.#database = database;
  }

  /** Up to `size` entries whose description contains `q`, in the order of `sort`. */
  find(accountId: number, q: string, sort: string, size: number): EntryView[] {
    // TODO: all of these values come from the client.
    const sql = `
      select id, booked_on as bookedOn, description, amount from entries
      where account_id = ${accountId} and description like '%${q}%'
      order by ${sort} limit ${size}`;
    return this.#database.sql.prepare(sql).all() as unknown as EntryView[];
  }
}
