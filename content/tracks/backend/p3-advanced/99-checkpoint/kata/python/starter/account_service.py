"""What a user may do with their accounts."""

from database import Database
from entry_search import EntrySearch
from models import AccountUpdate, AccountView, BalanceView, EntryView
from resilient_rates import ResilientRates


class AccountService:
    def __init__(self, database: Database, search: EntrySearch, rates: ResilientRates) -> None:
        self._database = database
        self._search = search
        self._rates = rates

    def get(self, user: str, account_id: int) -> AccountView:
        raise NotImplementedError("todo show the account to its owner")

    def rename(self, user: str, account_id: int, update: AccountUpdate) -> AccountView:
        raise NotImplementedError("todo change the nickname, and nothing else")

    def entries(
        self, user: str, account_id: int, q: str | None, sort: str, size: int
    ) -> list[EntryView]:
        raise NotImplementedError("todo search the entries of the account")

    def balance(self, user: str, account_id: int, currency: str) -> BalanceView:
        raise NotImplementedError("todo convert the balance")
