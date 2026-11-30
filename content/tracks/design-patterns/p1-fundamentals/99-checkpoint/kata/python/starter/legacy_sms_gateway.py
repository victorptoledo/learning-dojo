class LegacySmsGateway:
    """The telecom operator's client library. You cannot change it. Numbers are digits only
    ("351912345678", no "+" or spaces), bodies are at most 160 characters, and a failed send
    returns False instead of raising."""

    def send_sms(self, digits: str, body: str) -> bool:
        return digits.isdigit() and len(body) <= 160
