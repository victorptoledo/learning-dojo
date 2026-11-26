from datetime import date, timedelta

from sale import Sale


class SaleArchive:
    """Stands in for the shop's sales database. In real life this would run a query; here it
    returns a fixed list. Leave the data as it is."""

    def all(self) -> list[Sale]:
        today = date.today()
        return [
            Sale("coffee", today, 350),
            Sale("croissant", today, 280),
            Sale("coffee", today, 350),
            Sale("tea", today - timedelta(days=1), 300),
        ]

    def sales_on(self, day: date) -> list[Sale]:
        return [sale for sale in self.all() if sale.day == day]
