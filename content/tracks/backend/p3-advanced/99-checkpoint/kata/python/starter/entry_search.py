"""Searches the statement entries of an account."""

from database import Database
from models import EntryView


class EntrySearch:
    def __init__(self, database: Database) -> None:
        self._database = database

    def find(self, account_id: int, q: str | None, sort: str, size: int) -> list[EntryView]:
        """Up to `size` entries whose description contains `q`, in the order of `sort`."""
        # TODO: all of these values come from the client.
        sql = (
            f"select id, booked_on, description, amount from entries where account_id = {account_id}"
            f" and description like '%{q or ''}%' order by {sort} limit {size}"
        )
        rows = self._database.connection.execute(sql)
        return [
            EntryView(id=id_, booked_on=booked_on, description=description, amount=amount)
            for id_, booked_on, description, amount in rows
        ]
