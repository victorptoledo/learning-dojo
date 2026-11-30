from collections.abc import Mapping
from types import MappingProxyType

from parcel import Parcel
from shipping_rules import ShippingRule, built_in


class ShippingCalculator:
    """Looks up the rule for a method and applies it. New methods arrive as data, not as
    branches."""

    def __init__(self, rules: Mapping[str, ShippingRule] | None = None) -> None:
        self._rules = MappingProxyType(dict(built_in() if rules is None else rules))

    def quote_cents(self, method: str | None, parcel: Parcel) -> int:
        rule = self._rules.get(method) if method is not None else None
        if rule is None:
            raise ValueError(f"unknown shipping method: {method}")
        return rule(parcel)

    def methods(self) -> list[str]:
        return sorted(self._rules)

    def with_rule(self, method: str, rule: ShippingRule) -> "ShippingCalculator":
        """A new calculator that also knows `method`; this one is unchanged."""
        return ShippingCalculator({**self._rules, method: rule})

    def cheapest(self, parcel: Parcel) -> str:
        """The method with the lowest price for the parcel, skipping methods that refuse it."""
        prices = {}
        for method, rule in self._rules.items():
            try:
                prices[method] = rule(parcel)
            except ValueError:
                continue
        if not prices:
            raise ValueError("no method can ship this parcel")
        return min(prices, key=lambda method: (prices[method], method))
