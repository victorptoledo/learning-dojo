from decimal import ROUND_HALF_EVEN, Decimal

from adapters.console_transfer_log import ConsoleTransferLog
from adapters.in_memory_bank import InMemoryBank
from adapters.legacy_fx_rates import LegacyFxRates
from domain.model import Account, Transfer
from domain.ports import Accounts, ExchangeRates, Transactions, TransferLog
from legacy.fx_feed import LegacyFxFeed


class TransferService:
    """Naive: the use case works through its ports, but a handy factory wires the real adapters
    itself, so the domain now depends on them. The structure tests must catch it."""

    def __init__(self, accounts: Accounts, rates: ExchangeRates, transactions: Transactions, log: TransferLog) -> None:
        self._accounts = accounts
        self._rates = rates
        self._transactions = transactions
        self._log = log

    @classmethod
    def for_bank(cls, bank: InMemoryBank, feed: LegacyFxFeed) -> "TransferService":
        return cls(bank, LegacyFxRates(feed), bank, ConsoleTransferLog())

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
