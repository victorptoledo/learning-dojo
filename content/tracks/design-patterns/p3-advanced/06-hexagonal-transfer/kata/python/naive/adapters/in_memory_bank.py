from collections.abc import Callable

from domain.model import Account


class InMemoryBank:
    """Driven adapter: accounts in memory, with transactions that roll back by restoring a
    snapshot. It is both the Accounts and the Transactions port."""

    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}

    def open(self, account: Account) -> None:
        if account.account_id in self._accounts:
            raise ValueError(f"account exists: {account.account_id}")
        self._accounts[account.account_id] = account

    def find(self, account_id: str) -> Account | None:
        return self._accounts.get(account_id)

    def save(self, account: Account) -> None:
        if account.account_id not in self._accounts:
            raise ValueError(f"unknown account: {account.account_id}")
        self._accounts[account.account_id] = account

    def in_transaction[T](self, work: Callable[[], T]) -> T:
        snapshot = dict(self._accounts)
        try:
            return work()
        except BaseException:
            self._accounts = snapshot
            raise
