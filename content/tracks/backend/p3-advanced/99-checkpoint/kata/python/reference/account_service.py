"""What a user may do with their accounts."""

from dataclasses import replace
from decimal import ROUND_HALF_EVEN

from database import Database
from entry_search import EntrySearch
from errors import account_not_found
from models import Account, AccountUpdate, AccountView, BalanceView, EntryView
from resilient_rates import ResilientRates


class AccountService:
    def __init__(self, database: Database, search: EntrySearch, rates: ResilientRates) -> None:
        self._database = database
        self._search = search
        self._rates = rates

    def get(self, user: str, account_id: int) -> AccountView:
        return _view(self._owned(user, account_id))

    def rename(self, user: str, account_id: int, update: AccountUpdate) -> AccountView:
        account = self._owned(user, account_id)
        self._database.rename_account(account_id, update.nickname)
        return _view(replace(account, nickname=update.nickname))

    def entries(
        self, user: str, account_id: int, q: str | None, sort: str, size: int
    ) -> list[EntryView]:
        self._owned(user, account_id)
        return self._search.find(account_id, q, sort, size)

    def balance(self, user: str, account_id: int, currency: str) -> BalanceView:
        account = self._owned(user, account_id)
        quote = self._rates.rate(account.currency, currency)
        amount = (account.balance_cents * quote.rate).to_integral_value(ROUND_HALF_EVEN)
        return BalanceView(currency=currency, amount_cents=int(amount), stale=quote.stale)

    def _owned(self, user: str, account_id: int) -> Account:
        """The account if it exists and belongs to the user; the same 404 otherwise (BOLA)."""
        account = self._database.find_account(account_id)
        if account is None or account.owner != user:
            raise account_not_found()
        return account


def _view(account: Account) -> AccountView:
    return AccountView(
        id=account.id,
        nickname=account.nickname,
        currency=account.currency,
        balance_cents=account.balance_cents,
    )
