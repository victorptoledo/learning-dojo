"""The database that every instance of the API shares: SQLite. Written for you."""

import sqlite3
from decimal import Decimal

from models import Account

SCHEMA = """
create table accounts (
    id integer primary key, owner text not null, nickname text not null, currency text not null,
    balance_cents integer not null, overdraft_limit_cents integer not null
);
create table entries (
    id integer primary key, account_id integer not null references accounts,
    booked_on text not null, description text not null, amount integer not null
);
create table last_rates (pair text primary key, rate text not null);
"""


class Database:
    def __init__(self) -> None:
        self.connection = sqlite3.connect(":memory:", autocommit=True, check_same_thread=False)
        """Runs any SQL: `connection.execute(sql, parameters)` gives the rows."""
        self.connection.executescript(SCHEMA)

    def add_account(
        self,
        owner: str,
        nickname: str,
        currency: str,
        balance_cents: int,
        overdraft_limit_cents: int = 0,
    ) -> int:
        """Gives the id of the new account."""
        row = self.connection.execute(
            "insert into accounts (owner, nickname, currency, balance_cents, overdraft_limit_cents)"
            " values (?, ?, ?, ?, ?) returning id",
            (owner, nickname, currency, balance_cents, overdraft_limit_cents),
        ).fetchone()
        return row[0]

    def find_account(self, account_id: int) -> Account | None:
        row = self.connection.execute(
            "select id, owner, nickname, currency, balance_cents, overdraft_limit_cents"
            " from accounts where id = ?",
            (account_id,),
        ).fetchone()
        return Account(*row) if row else None

    def rename_account(self, account_id: int, nickname: str) -> None:
        self.connection.execute(
            "update accounts set nickname = ? where id = ?", (nickname, account_id)
        )

    def add_entry(self, account_id: int, booked_on: str, description: str, amount: int) -> None:
        self.connection.execute(
            "insert into entries (account_id, booked_on, description, amount) values (?, ?, ?, ?)",
            (account_id, booked_on, description, amount),
        )

    def save_rate(self, pair: str, rate: Decimal) -> None:
        """Keeps the last rate of a pair such as "USD:EUR"."""
        self.connection.execute("replace into last_rates values (?, ?)", (pair, str(rate)))

    def last_rate(self, pair: str) -> Decimal | None:
        row = self.connection.execute(
            "select rate from last_rates where pair = ?", (pair,)
        ).fetchone()
        return Decimal(row[0]) if row else None
