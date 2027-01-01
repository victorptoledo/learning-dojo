"""Searches the statement entries of an account."""

from database import Database
from errors import bad_request
from models import EntryView

ORDER_BY = {
    "bookedOn": "booked_on",
    "-bookedOn": "booked_on desc",
    "amount": "amount",
    "-amount": "amount desc",
}


class EntrySearch:
    def __init__(self, database: Database) -> None:
        self._database = database

    def find(self, account_id: int, q: str | None, sort: str, size: int) -> list[EntryView]:
        """Up to `size` entries whose description contains `q`, in the order of `sort`."""
        if sort not in ORDER_BY:
            raise bad_request(f"sort must be one of {', '.join(ORDER_BY)}")
        text = (q or "").replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        rows = self._database.connection.execute(
            "select id, booked_on, description, amount from entries"
            " where account_id = ? and lower(description) like lower(?) escape '\\'"
            f" order by {ORDER_BY[sort]}, id limit ?",
            (account_id, f"%{text}%", size),
        )
        return [
            EntryView(id=id_, booked_on=booked_on, description=description, amount=amount)
            for id_, booked_on, description, amount in rows
        ]
