// The driven ports: what the transfer use case needs from the world, in its own terms.
import type { Account, Transfer } from "./model.ts";

/** Where accounts live (the repository). */
export interface Accounts {
  find(id: string): Account | undefined;
  save(account: Account): void;
}

/** How many units of `to` one unit of `from` buys; throws a RateUnavailableError. */
export interface ExchangeRates {
  rate(from: string, to: string): number;
}

/** The unit of work: everything saved inside `work` commits together or not at all. */
export interface Transactions {
  inTransaction<T>(work: () => T): T;
}

/** Told about every committed transfer. */
export interface TransferLog {
  record(transfer: Transfer): void;
}
