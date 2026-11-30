from datetime import date

from sale_archive import SaleArchive


class DailyReport:
    """Prints today's sales per product. It works, but it decides where the sales come from,
    what day it is, how to add them up and how to print them, all in one method, so nothing
    here can be tested without the real database and the real clock."""

    def render(self) -> str:
        today = date.today()
        totals: dict[str, int] = {}
        grand = 0
        for sale in SaleArchive().all():
            if sale.day == today:
                totals[sale.product] = totals.get(sale.product, 0) + sale.cents
                grand += sale.cents
        if not totals:
            return f"No sales on {today.isoformat()}"
        lines = [f"Sales on {today.isoformat()}"]
        for product in sorted(totals):
            cents = totals[product]
            lines.append(f"{product}: {cents // 100}.{cents % 100:02d}")
        lines.append(f"TOTAL: {grand // 100}.{grand % 100:02d}")
        return "\n".join(lines)


if __name__ == "__main__":
    print(DailyReport().render())
