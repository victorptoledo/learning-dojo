import type { Database } from "./database.ts";
import type { EntrySearch } from "./entrySearch.ts";
import type { Account, AccountUpdate, AccountView, BalanceView, EntryView } from "./models.ts";
import { convert } from "./money.ts";
import { accountNotFound } from "./problems.ts";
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
    return toView(this.#owned(user, id));
  }

  rename(user: string, id: number, update: AccountUpdate): AccountView {
    const account = this.#owned(user, id);
    this.database.renameAccount(id, update.nickname);
    return toView({ ...account, nickname: update.nickname });
  }

  entries(user: string, id: number, q: string, sort: string, size: number): EntryView[] {
    this.#owned(user, id);
    return this.search.find(id, q, sort, size);
  }

  async balance(user: string, id: number, currency: string): Promise<BalanceView> {
    const account = this.#owned(user, id);
    const { rate, stale } = await this.rates.rate(account.currency, currency);
    return { currency, amountCents: convert(account.balanceCents, rate), stale };
  }

  /** The account if it exists and belongs to the user; the same 404 otherwise (BOLA). */
  #owned(user: string, id: number): Account {
    const account = this.database.findAccount(id);
    if (account?.owner !== user) throw accountNotFound();
    return account;
  }
}

/** Only the fields of the view, never the whole account. */
function toView({ id, nickname, currency, balanceCents }: Account): AccountView {
  return { id, nickname, currency, balanceCents };
}
