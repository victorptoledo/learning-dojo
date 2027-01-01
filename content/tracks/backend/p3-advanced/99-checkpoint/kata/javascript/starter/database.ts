/** The database that every instance of the API shares: SQLite. Written for you. */
import { DatabaseSync } from "node:sqlite";
import type { Account } from "./models.ts";
import type { RateMillionths } from "./money.ts";

export class Database {
  /** Runs any SQL: `sql.prepare("select ...").all(...parameters)` gives the rows. */
  readonly sql = new DatabaseSync(":memory:");

  constructor() {
    this.sql.exec(`
      create table accounts (
        id integer primary key, owner text not null, nickname text not null, currency text not null,
        balance_cents integer not null, overdraft_limit_cents integer not null
      );
      create table entries (
        id integer primary key, account_id integer not null references accounts,
        booked_on text not null, description text not null, amount integer not null
      );
      create table last_rates (pair text primary key, rate integer not null);
    `);
  }

  /** Gives the id of the new account. */
  addAccount(owner: string, nickname: string, currency: string, balanceCents: number, overdraftLimitCents = 0): number {
    const insert = this.sql.prepare(
      `insert into accounts (owner, nickname, currency, balance_cents, overdraft_limit_cents)
       values (?, ?, ?, ?, ?)`,
    );
    return Number(insert.run(owner, nickname, currency, balanceCents, overdraftLimitCents).lastInsertRowid);
  }

  findAccount(id: number): Account | undefined {
    const select = this.sql.prepare(
      `select id, owner, nickname, currency, balance_cents as balanceCents,
              overdraft_limit_cents as overdraftLimitCents
       from accounts where id = ?`,
    );
    return select.get(id) as Account | undefined;
  }

  renameAccount(id: number, nickname: string): void {
    this.sql.prepare("update accounts set nickname = ? where id = ?").run(nickname, id);
  }

  addEntry(accountId: number, bookedOn: string, description: string, amount: number): void {
    this.sql
      .prepare("insert into entries (account_id, booked_on, description, amount) values (?, ?, ?, ?)")
      .run(accountId, bookedOn, description, amount);
  }

  /** Keeps the last rate of a pair such as "USD:EUR". */
  saveRate(pair: string, rate: RateMillionths): void {
    this.sql.prepare("replace into last_rates values (?, ?)").run(pair, rate);
  }

  lastRate(pair: string): RateMillionths | undefined {
    const row = this.sql.prepare("select rate from last_rates where pair = ?").get(pair);
    return row?.["rate"] as RateMillionths | undefined;
  }
}
