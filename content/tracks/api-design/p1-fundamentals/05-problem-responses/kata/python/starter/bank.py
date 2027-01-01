"""The bank, in memory. Written for you."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """The names are `amount_cents` in Python and `amountCents` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class Account(CamelModel):
    """A bank account. Balances are in cents."""

    id: str
    owner: str
    balance_cents: int
    frozen: bool = False


class WithdrawalRequest(CamelModel):
    """What a client sends to withdraw money."""

    amount_cents: int = Field(gt=0)
    reference: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=140)
    ]


class Withdrawal(CamelModel):
    """A withdrawal that went through."""

    id: int
    account_id: str
    amount_cents: int
    reference: str
    balance_after_cents: int


class AccountNotFound(Exception):
    def __init__(self, account_id: str) -> None:
        super().__init__(f"account {account_id} does not exist")


class AccountFrozen(Exception):
    def __init__(self, account_id: str) -> None:
        super().__init__(f"account {account_id} is frozen")


class InsufficientFunds(Exception):
    def __init__(self, balance_cents: int, requested_cents: int) -> None:
        super().__init__(f"balance {balance_cents} is less than the {requested_cents} requested")
        self.balance_cents = balance_cents
        self.requested_cents = requested_cents


class Bank:
    """Seeded with acc-1 (Ada, 100.00), acc-2 (Linus, 5.00) and acc-3 (Grace, 20.00, frozen)."""

    def __init__(self) -> None:
        self._accounts = {
            "acc-1": Account(id="acc-1", owner="Ada", balance_cents=10_000),
            "acc-2": Account(id="acc-2", owner="Linus", balance_cents=500),
            "acc-3": Account(id="acc-3", owner="Grace", balance_cents=2_000, frozen=True),
        }
        self._next_withdrawal = 1

    def account(self, account_id: str) -> Account:
        if account_id not in self._accounts:
            raise AccountNotFound(account_id)
        return self._accounts[account_id]

    def withdraw(self, account_id: str, request: WithdrawalRequest) -> Withdrawal:
        account = self.account(account_id)
        amount = request.amount_cents
        if amount == 666:
            # A bug deep in a dependency: its message is not for clients.
            raise ConnectionError("LedgerClient failed at 10.0.3.7:5432 (user=ledger_rw)")
        if account.frozen:
            raise AccountFrozen(account_id)
        if account.balance_cents < amount:
            raise InsufficientFunds(account.balance_cents, amount)
        balance = account.balance_cents - amount
        self._accounts[account_id] = account.model_copy(update={"balance_cents": balance})
        withdrawal = Withdrawal(
            id=self._next_withdrawal,
            account_id=account_id,
            amount_cents=amount,
            reference=request.reference,
            balance_after_cents=balance,
        )
        self._next_withdrawal += 1
        return withdrawal
