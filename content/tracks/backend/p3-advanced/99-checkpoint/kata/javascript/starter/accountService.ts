import type { Database } from "./database.ts";
import type { EntrySearch } from "./entrySearch.ts";
import type { AccountUpdate, AccountView, BalanceView, EntryView } from "./models.ts";
import type { ResilientRates } from "./resilientRates.ts";

/** What a user may do with their accounts. */
export class AccountService {
  readonly database: Database;
  readonly search: EntrySearch;
  readonly rates: ResilientRates;

  constructor(database: Database, search: EntrySearch, rates: ResilientRates) {
    this.database = database;
    this.search = search;
    this.rates = rates;
  }

  get(user: string, id: number): AccountView {
    throw new Error(`todo show account ${id} to ${user}, if it is theirs`);
  }

  rename(user: string, id: number, update: AccountUpdate): AccountView {
    throw new Error(`todo ${user} changes the nickname of ${id} to ${update.nickname}, and nothing else`);
  }

  entries(user: string, id: number, q: string, sort: string, size: number): EntryView[] {
    throw new Error(`todo search the entries of ${id} for ${user}: ${q}, ${sort}, ${size}`);
  }

  async balance(user: string, id: number, currency: string): Promise<BalanceView> {
    throw new Error(`todo convert the balance of ${id} to ${currency} for ${user}`);
  }
}
