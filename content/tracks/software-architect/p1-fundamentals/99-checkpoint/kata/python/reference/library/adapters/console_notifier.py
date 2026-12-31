class ConsoleNotifier:
    """Driven adapter: messages to members, on the console."""

    def send(self, member_id: str, message: str) -> None:
        print(f"to {member_id}: {message}")
