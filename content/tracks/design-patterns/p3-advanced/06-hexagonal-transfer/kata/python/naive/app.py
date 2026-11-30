"""The composition root: the only module that knows both the domain and the adapters."""

from adapters.console_transfer_log import ConsoleTransferLog
from adapters.in_memory_bank import InMemoryBank
from adapters.legacy_fx_rates import LegacyFxRates
from domain.transfer_service import TransferService
from legacy.fx_feed import LegacyFxFeed


def transfer_service(bank: InMemoryBank, feed: LegacyFxFeed) -> TransferService:
    return TransferService(bank, LegacyFxRates(feed), bank, ConsoleTransferLog())
