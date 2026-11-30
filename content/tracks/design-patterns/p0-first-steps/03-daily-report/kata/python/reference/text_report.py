from daily_totals import DailyTotals


def format_report(totals: DailyTotals) -> str:
    """How the totals look on paper. Changing the layout only touches this module."""
    day = totals.day.isoformat()
    if not totals.by_product:
        return f"No sales on {day}"
    lines = [f"Sales on {day}"]
    lines += [f"{product}: {money(cents)}" for product, cents in totals.by_product.items()]
    lines.append(f"TOTAL: {money(totals.grand_total())}")
    return "\n".join(lines)


def money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"
