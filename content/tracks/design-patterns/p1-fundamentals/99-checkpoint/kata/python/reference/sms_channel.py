from legacy_sms_gateway import LegacySmsGateway
from messages import DeliveryError, Message

MAX_BODY = 160


class SmsChannel:
    """Adapter: hides the operator library's digits-only numbers, 160-character limit and
    booleans."""

    def __init__(self, operator: LegacySmsGateway) -> None:
        self._operator = operator

    def deliver(self, message: Message) -> None:
        digits = message.to.replace("+", "").replace(" ", "")
        body = message.text
        if len(body) > MAX_BODY:
            body = body[: MAX_BODY - 3] + "..."
        if not self._operator.send_sms(digits, body):
            raise DeliveryError(f"sms to {message.to} failed")
