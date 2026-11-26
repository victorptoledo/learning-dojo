"""These tests describe the design you are refactoring towards, so they fail to import until the
ports and adapters exist (see README.md)."""

from decimal import Decimal

import pytest
from adapters.in_memory_bank import InMemoryBank
from adapters.legacy_fx_rates import LegacyFxRates
from domain.model import Account, Transfer
from domain.transfer_service import TransferService
from legacy.fx_feed import LegacyFxFeed


class FixedRates:
    def rate(self, source: str, target: str) -> Decimal:
        return Decimal(1)


class ListLog:
    def __init__(self) -> None:
        self.transfers: list[Transfer] = []

    def record(self, transfer: Transfer) -> None:
        self.transfers.append(transfer)


def test_money_moves_between_accounts_in_the_same_currency():
    bank = InMemoryBank()
    bank.open(Account("a", "EUR", 10_000))
    bank.open(Account("b", "EUR", 0))
    log = ListLog()
    service = TransferService(bank, FixedRates(), bank, log)

    service.transfer("a", "b", 2_500)

    assert bank.find("a").balance_cents == 7_500
    assert bank.find("b").balance_cents == 2_500
    assert len(log.transfers) == 1


def test_the_legacy_feed_hides_behind_an_anti_corruption_layer():
    assert LegacyFxRates(LegacyFxFeed()).rate("EUR", "USD") == Decimal("1.0842")


def test_a_failed_transfer_changes_nothing():
    bank = InMemoryBank()
    bank.open(Account("a", "EUR", 10_000))
    service = TransferService(bank, FixedRates(), bank, ListLog())
    with pytest.raises(ValueError):
        service.transfer("a", "nobody", 100)
    assert bank.find("a").balance_cents == 10_000
