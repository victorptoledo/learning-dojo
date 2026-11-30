import type { Account } from "../domain/model.ts";
import type { Accounts, Transactions } from "../domain/ports.ts";

/** Driven adapter: accounts in memory, with transactions that roll back by restoring a snapshot. */
export class InMemoryBank implements Accounts, Transactions {
  private accounts = new Map<string, Account>();

  open(account: Account): void {
    if (this.accounts.has(account.id)) {
      throw new RangeError(`account exists: ${account.id}`);
    }
    this.accounts.set(account.id, account);
  }

  find(id: string): Account | undefined {
    return this.accounts.get(id);
  }

  save(account: Account): void {
    if (!this.accounts.has(account.id)) {
      throw new RangeError(`unknown account: ${account.id}`);
    }
    this.accounts.set(account.id, account);
  }

  inTransaction<T>(work: () => T): T {
    const snapshot = new Map(this.accounts);
    try {
      return work();
    } catch (error) {
      this.accounts = snapshot;
      throw error;
    }
  }
}
