import { ConsoleTransferLog } from "../adapters/consoleTransferLog.ts";
import type { InMemoryBank } from "../adapters/inMemoryBank.ts";
import { LegacyFxRates } from "../adapters/legacyFxRates.ts";
import type { LegacyFxFeed } from "../legacy/fxFeed.ts";
import type { Account, Transfer } from "./model.ts";
import type { Accounts, ExchangeRates, Transactions, TransferLog } from "./ports.ts";
import { roundHalfEven } from "./rounding.ts";

/**
 * Naive: the use case works through its ports, but a handy factory wires the real adapters
 * itself, so the domain now depends on them. The structure tests must catch it.
 */
export class TransferService {
  private readonly accounts: Accounts;
  private readonly rates: ExchangeRates;
  private readonly transactions: Transactions;
  private readonly log: TransferLog;

  constructor(accounts: Accounts, rates: ExchangeRates, transactions: Transactions, log: TransferLog) {
    this.accounts = accounts;
    this.rates = rates;
    this.transactions = transactions;
    this.log = log;
  }

  static forBank(bank: InMemoryBank, feed: LegacyFxFeed): TransferService {
    return new TransferService(bank, new LegacyFxRates(feed), bank, new ConsoleTransferLog());
  }

  transfer(fromId: string, toId: string, cents: number): Transfer {
    if (cents <= 0) {
      throw new RangeError("amount must be positive");
    }
    if (fromId === toId) {
      throw new RangeError("cannot transfer to the same account");
    }
    const transfer = this.transactions.inTransaction((): Transfer => {
      const from = this.load(fromId);
      const to = this.load(toId);
      const rate = from.currency === to.currency ? 1 : this.rates.rate(from.currency, to.currency);
      const credited = roundHalfEven(rate * cents);
      this.accounts.save(from.withdraw(cents));
      this.accounts.save(to.deposit(credited));
      return { from: fromId, to: toId, debitedCents: cents, creditedCents: credited, rate };
    });
    this.log.record(transfer);
    return transfer;
  }

  private load(id: string): Account {
    const account = this.accounts.find(id);
    if (account === undefined) {
      throw new RangeError(`unknown account: ${id}`);
    }
    return account;
  }
}
