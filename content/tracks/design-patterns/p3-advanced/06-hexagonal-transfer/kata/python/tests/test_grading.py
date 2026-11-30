import ast
import dataclasses
from decimal import Decimal
from pathlib import Path

import pytest
from adapters.in_memory_bank import InMemoryBank
from adapters.legacy_fx_rates import LegacyFxRates
from app import transfer_service
from domain import ports
from domain.model import Account, InsufficientFunds, RateUnavailable, Transfer
from domain.transfer_service import TransferService
from legacy.fx_feed import LegacyFxFeed


class Log:
    def __init__(self) -> None:
        self.transfers: list[Transfer] = []

    def record(self, transfer: Transfer) -> None:
        self.transfers.append(transfer)


class NoRates:
    def rate(self, source: str, target: str) -> Decimal:
        raise AssertionError(f"no rate needed for {source} to {target}")


class OneToOne:
    def rate(self, source: str, target: str) -> Decimal:
        return Decimal(1)


@pytest.fixture
def bank() -> InMemoryBank:
    return InMemoryBank()


@pytest.fixture
def log() -> Log:
    return Log()


def service(bank: InMemoryBank, log: Log) -> TransferService:
    return TransferService(bank, LegacyFxRates(LegacyFxFeed()), bank, log)


def balance(bank: InMemoryBank, account_id: str) -> int:
    account = bank.find(account_id)
    assert account is not None
    return account.balance_cents


def test_transfers_convert_with_the_rate_of_the_feed(bank, log):
    bank.open(Account("eur", "EUR", 50_000))
    bank.open(Account("usd", "USD", 0))
    transfer = service(bank, log).transfer("eur", "usd", 10_000)
    assert transfer == Transfer("eur", "usd", 10_000, 10_842, Decimal("1.0842"))
    assert (balance(bank, "eur"), balance(bank, "usd")) == (40_000, 10_842)
    assert log.transfers == [transfer]


def test_the_anti_corruption_layer_inverts_one_way_pairs_and_translates_errors():
    rates = LegacyFxRates(LegacyFxFeed())
    assert rates.rate("GBP", "EUR") == Decimal("1.1650")
    assert rates.rate("USD", "EUR") == Decimal("0.922339")
    assert rates.rate("EUR", "GBP") == Decimal("0.858369")
    with pytest.raises(RateUnavailable):
        rates.rate("EUR", "JPY")


def test_the_inverse_rate_brings_the_money_back(bank, log):
    bank.open(Account("usd", "USD", 10_842))
    bank.open(Account("eur", "EUR", 0))
    service(bank, log).transfer("usd", "eur", 10_842)
    assert balance(bank, "eur") == 10_000


def test_same_currency_transfers_never_ask_for_a_rate(bank, log):
    bank.open(Account("a", "EUR", 1_000))
    bank.open(Account("b", "EUR", 0))
    TransferService(bank, NoRates(), bank, log).transfer("a", "b", 999)
    assert (balance(bank, "a"), balance(bank, "b")) == (1, 999)


def test_a_failed_transfer_leaves_every_balance_alone(bank, log):
    bank.open(Account("eur", "EUR", 1_000))
    bank.open(Account("jpy", "JPY", 0))
    bank.open(Account("eur2", "EUR", 0))
    with pytest.raises(RateUnavailable):
        service(bank, log).transfer("eur", "jpy", 100)
    with pytest.raises(InsufficientFunds):
        service(bank, log).transfer("eur", "eur2", 5_000)
    with pytest.raises(ValueError, match="^unknown account: ghost$"):
        service(bank, log).transfer("eur", "ghost", 100)
    with pytest.raises(ValueError):
        service(bank, log).transfer("eur", "eur", 100)
    with pytest.raises(ValueError):
        service(bank, log).transfer("eur", "jpy", 0)
    assert (balance(bank, "eur"), balance(bank, "jpy"), balance(bank, "eur2")) == (1_000, 0, 0)
    assert log.transfers == [], "only committed transfers are logged"


def test_the_unit_of_work_rolls_back_a_half_written_transfer(bank, log):
    bank.open(Account("a", "EUR", 1_000))
    bank.open(Account("b", "EUR", 0))

    class FailsOnSecondSave:
        saves = 0

        def find(self, account_id: str) -> Account | None:
            return bank.find(account_id)

        def save(self, account: Account) -> None:
            self.saves += 1
            if self.saves == 2:
                raise OSError("disk full")
            bank.save(account)

    with pytest.raises(OSError):
        TransferService(FailsOnSecondSave(), OneToOne(), bank, log).transfer("a", "b", 400)
    assert balance(bank, "a") == 1_000, "the first save must be rolled back by the transaction"
    assert balance(bank, "b") == 0
    assert log.transfers == []


def test_the_composition_root_wires_the_real_adapters(bank, capsys):
    bank.open(Account("eur", "EUR", 100))
    bank.open(Account("usd", "USD", 0))
    transfer = transfer_service(bank, LegacyFxFeed()).transfer("eur", "usd", 100)
    assert transfer.credited_cents == 108
    assert balance(bank, "usd") == 108
    assert "eur" in capsys.readouterr().out


def test_accounts_are_values():
    assert dataclasses.is_dataclass(Account) and Account.__dataclass_params__.frozen, "Account should be a frozen dataclass"
    account = Account("x", "EUR", 100)
    assert account.withdraw(60) == Account("x", "EUR", 40)
    assert account == Account("x", "EUR", 100)
    with pytest.raises(InsufficientFunds):
        account.withdraw(101)


def test_structure_the_service_depends_on_ports_only(bank, log):
    for name in ("Accounts", "ExchangeRates", "Transactions", "TransferLog"):
        port = getattr(ports, name, None)
        assert port is not None and getattr(port, "_is_protocol", False), f"domain.ports.{name} should be a Protocol (a port)"
    rates = OneToOne()
    held = list(vars(TransferService(bank, rates, bank, log)).values())
    assert sorted(map(id, held)) == sorted(map(id, [bank, rates, bank, log])), (
        "TransferService should hold its four ports and nothing else"
    )
    assert isinstance(bank, ports.Accounts) and isinstance(bank, ports.Transactions)
    assert isinstance(LegacyFxRates(LegacyFxFeed()), ports.ExchangeRates)


def imported_modules(path: Path) -> set[str]:
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module)
    return found


def test_structure_the_domain_knows_no_adapter_and_no_legacy_code():
    domain = sorted(Path("domain").glob("*.py"))
    assert len([p for p in domain if p.name != "__init__.py"]) >= 3, "expected the model, the ports and the service in domain/"
    for path in domain:
        for module in imported_modules(path):
            assert not module.startswith(("adapters", "legacy", "app")), f"{path} must not depend on {module}"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
        assert not {"InMemoryBank", "LegacyFxFeed", "print"} & names, f"{path} names an adapter or prints"
    for path in Path(".").rglob("*.py"):
        if path.parts[0] in ("adapters", "legacy", "tests") or path.name == "app.py":
            continue
        assert "LegacyFxFeed" not in path.read_text(encoding="utf-8"), f"{path}: only the adapters and app.py may know the feed"
