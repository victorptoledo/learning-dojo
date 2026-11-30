from decimal import ROUND_HALF_EVEN, Decimal

from domain.model import Account, Transfer
from domain.ports import Accounts, ExchangeRates, Transactions, TransferLog


class TransferService:
    """The application service: the use case "transfer money", in terms of its ports only."""

    def __init__(self, accounts: Accounts, rates: ExchangeRates, transactions: Transactions, log: TransferLog) -> None:
        self._accounts = accounts
        self._rates = rates
        self._transactions = transactions
        self._log = log

    def transfer(self, from_id: str, to_id: str, cents: int) -> Transfer:
        if cents <= 0:
            raise ValueError("amount must be positive")
        if from_id == to_id:
            raise ValueError("cannot transfer to the same account")

        def work() -> Transfer:
            source = self._load(from_id)
            target = self._load(to_id)
            if source.currency == target.currency:
                rate = Decimal(1)
            else:
                rate = self._rates.rate(source.currency, target.currency)
            credited = int((rate * cents).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))
            self._accounts.save(source.withdraw(cents))
            self._accounts.save(target.deposit(credited))
            return Transfer(from_id, to_id, cents, credited, rate)

        transfer = self._transactions.in_transaction(work)
        self._log.record(transfer)
        return transfer

    def _load(self, account_id: str) -> Account:
        account = self._accounts.find(account_id)
        if account is None:
            raise ValueError(f"unknown account: {account_id}")
        return account
