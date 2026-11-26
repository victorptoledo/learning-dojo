class AuditLog:
    """Records every quote for the auditors."""

    def __init__(self) -> None:
        self._entries: list[str] = []

    def record(self, entry: str) -> None:
        self._entries.append(entry)

    def entries(self) -> list[str]:
        return list(self._entries)


class SalesTeamMail:
    """Tells the sales team about big quotes."""

    def __init__(self) -> None:
        self._outbox: list[str] = []

    def send(self, text: str) -> None:
        self._outbox.append(text)

    def outbox(self) -> list[str]:
        return list(self._outbox)
