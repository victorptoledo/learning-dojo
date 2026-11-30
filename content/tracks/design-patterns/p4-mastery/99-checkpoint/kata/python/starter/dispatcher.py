"""Sends notifications by email, SMS and push. Three teams added a layer each "to make it
extensible": a global config, a strategy per channel, a factory for the strategies and a
provider for the factory. It works, and tests/test_visible.py pins what it does."""


class Config:
    """Global settings, one instance for the whole application."""

    _instance: "Config | None" = None

    def __init__(self) -> None:
        self.quiet_start = 22
        self.quiet_end = 7
        self.sms_max = 160
        self.push_max = 40

    @classmethod
    def get_instance(cls) -> "Config":
        if cls._instance is None:
            cls._instance = Config()
        return cls._instance


class NotificationStrategy:
    def format(self, user: str, text: str) -> str:
        raise NotImplementedError


class EmailStrategy(NotificationStrategy):
    def format(self, user: str, text: str) -> str:
        return f"EMAIL {user}: {text}"


class SmsStrategy(NotificationStrategy):
    def format(self, user: str, text: str) -> str:
        limit = Config.get_instance().sms_max
        if len(text) > limit:
            text = text[: limit - 3] + "..."
        return f"SMS {user}: {text}"


class PushStrategy(NotificationStrategy):
    def format(self, user: str, text: str) -> str:
        limit = Config.get_instance().push_max
        if len(text) > limit:
            text = text[:limit]
        return f"PUSH {user}: {text}"


class NotificationStrategyFactory:
    def create(self, kind: str) -> NotificationStrategy | None:
        if kind == "email":
            return EmailStrategy()
        elif kind == "sms":
            return SmsStrategy()
        elif kind == "push":
            return PushStrategy()
        return None


class NotificationStrategyFactoryProvider:
    _instance: "NotificationStrategyFactoryProvider | None" = None

    @classmethod
    def get_instance(cls) -> "NotificationStrategyFactoryProvider":
        if cls._instance is None:
            cls._instance = NotificationStrategyFactoryProvider()
        return cls._instance

    def factory(self) -> NotificationStrategyFactory:
        return NotificationStrategyFactory()


class Dispatcher:
    def __init__(self) -> None:
        self._sent: list[str] = []
        self._held: list[str] = []
        self._held_kinds: list[str] = []
        self._cost = 0

    def send(self, kind: str, user: str, text: str | None, hour: int) -> bool:
        """Sends now, or holds an SMS or push during quiet hours. Returns whether it was sent."""
        strategy = NotificationStrategyFactoryProvider.get_instance().factory().create(kind)
        if strategy is None:
            raise ValueError(f"unknown channel: {kind}")
        if text is None or text.strip() == "":
            raise ValueError("text is required")
        if hour < 0 or hour > 23:
            raise ValueError("hour must be 0-23")
        message = strategy.format(user, text)
        config = Config.get_instance()
        if kind == "sms":
            if hour >= config.quiet_start or hour < config.quiet_end:
                self._held.append(message)
                self._held_kinds.append("sms")
                return False
            self._sent.append(message)
            self._cost = self._cost + 5
            return True
        elif kind == "push":
            if hour >= config.quiet_start or hour < config.quiet_end:
                self._held.append(message)
                self._held_kinds.append("push")
                return False
            self._sent.append(message)
            self._cost = self._cost + 1
            return True
        else:
            self._sent.append(message)
            return True

    def release_held(self, hour: int) -> int:
        """Outside quiet hours, sends everything held, in order. Returns how many were sent."""
        if hour < 0 or hour > 23:
            raise ValueError("hour must be 0-23")
        config = Config.get_instance()
        if hour >= config.quiet_start or hour < config.quiet_end:
            return 0
        count = 0
        for i in range(len(self._held)):
            self._sent.append(self._held[i])
            if self._held_kinds[i] == "sms":
                self._cost = self._cost + 5
            elif self._held_kinds[i] == "push":
                self._cost = self._cost + 1
            count += 1
        self._held.clear()
        self._held_kinds.clear()
        return count

    def sent(self) -> list[str]:
        return list(self._sent)

    def held(self) -> list[str]:
        return list(self._held)

    def cost_cents(self) -> int:
        return self._cost
