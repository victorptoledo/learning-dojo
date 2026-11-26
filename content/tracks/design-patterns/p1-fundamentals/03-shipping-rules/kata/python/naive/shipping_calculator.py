from collections.abc import Mapping

from parcel import Parcel
from shipping_rules import ShippingRule, built_in


class ShippingCalculator:
    """Naive: the rules are functions now, but the calculator still finds one by comparing
    names in a loop, a branch per method in disguise. The structure tests must catch it."""

    def __init__(self, rules: Mapping[str, ShippingRule] | None = None) -> None:
        self._rules = dict(built_in() if rules is None else rules)

    def quote_cents(self, method: str | None, parcel: Parcel) -> int:
        for name, rule in self._rules.items():
            if name == method:
                return rule(parcel)
        raise ValueError(f"unknown shipping method: {method}")

    def methods(self) -> list[str]:
        return sorted(self._rules)

    def with_rule(self, method: str, rule: ShippingRule) -> "ShippingCalculator":
        return ShippingCalculator({**self._rules, method: rule})

    def cheapest(self, parcel: Parcel) -> str:
        best, best_price = None, None
        for method in self.methods():
            try:
                price = self.quote_cents(method, parcel)
            except ValueError:
                continue
            if best_price is None or price < best_price:
                best, best_price = method, price
        if best is None:
            raise ValueError("no method can ship this parcel")
        return best
