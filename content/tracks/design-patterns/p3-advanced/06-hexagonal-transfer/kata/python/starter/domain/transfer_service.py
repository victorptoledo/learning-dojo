from decimal import ROUND_HALF_EVEN, Decimal

from adapters.in_memory_bank import ACCOUNTS
from domain.model import InsufficientFunds, RateUnavailable
from legacy.fx_feed import LegacyFxFeed


class TransferService:
    """Moves money between accounts. The domain reaches straight into the global account dict,
    the 2009 rate feed and the console, and it debits before it has checked everything: a
    transfer to an unknown account, or between currencies without a rate, loses the money."""

    def transfer(self, from_id: str, to_id: str, cents: int) -> None:
        source = ACCOUNTS.get(from_id)
        if source is None:
            raise ValueError(f"unknown account: {from_id}")
        if source.balance_cents < cents:
            raise InsufficientFunds(f"insufficient funds in {from_id}")
        source.balance_cents -= cents

        target = ACCOUNTS.get(to_id)
        if target is None:
            raise ValueError(f"unknown account: {to_id}")
        credited = cents
        if source.currency != target.currency:
            answer = LegacyFxFeed().quote(source.currency + target.currency)
            if answer == "N/A":
                raise RateUnavailable(f"{source.currency} to {target.currency}")
            rate = Decimal(answer.split("=")[1])
            credited = int((rate * cents).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))
        target.balance_cents += credited
        print(f"transferred {cents} {source.currency} from {from_id} to {to_id}")
