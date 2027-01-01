class ConsoleNotifier:
    """Driven adapter: messages to members, on the console."""

    @staticmethod
    def send(member_id: str, message: str) -> None:
        print(f"to {member_id}: {message}")
