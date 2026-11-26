def format_cents(cents: int) -> str:
    """1050 -> "10.50"."""
    return f"{cents // 100}.{cents % 100:02d}"
