"""The treasury department's rate feed, written in 2009. You cannot change it."""

_QUOTES = {"EURUSD": "1.0842", "GBPEUR": "1.1650", "USDJPY": "151.20"}


class LegacyFxFeed:
    """Ask for a pair such as "EURUSD" and it answers "EURUSD=1.0842", or "N/A" when it has no
    quote for that pair. It only knows each pair in one direction."""

    def quote(self, pair: str) -> str:
        rate = _QUOTES.get(pair)
        return "N/A" if rate is None else f"{pair}={rate}"
