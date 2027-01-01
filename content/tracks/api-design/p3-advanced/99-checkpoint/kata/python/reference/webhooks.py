"""Signed webhooks (Standard Webhooks), delivered at least once with exponential backoff."""

import base64
import hmac
import itertools
import json
from collections.abc import Mapping
from datetime import timedelta

from services import BackgroundJobs, Partner, Ticker, WebhookSender

RETRY_DELAYS = [timedelta(seconds=seconds) for seconds in (10, 20, 40, 80)]


class WebhookPublisher:
    def __init__(self, sender: WebhookSender, jobs: BackgroundJobs, ticker: Ticker) -> None:
        self._sender = sender
        self._jobs = jobs
        self._ticker = ticker
        self._ids = itertools.count(1)

    def publish(self, partner: Partner, type: str, data: Mapping[str, str]) -> None:
        event = {
            "id": f"evt_{next(self._ids)}",
            "type": type,
            "createdAt": self._ticker.now.isoformat().replace("+00:00", "Z"),
            "data": data,
        }
        self._attempt(partner, event["id"], json.dumps(event), 0)

    def _attempt(self, partner: Partner, event_id: str, body: str, retries: int) -> None:
        timestamp = str(int(self._ticker.now.timestamp()))
        headers = {
            "content-type": "application/json",
            "webhook-id": event_id,
            "webhook-timestamp": timestamp,
            "webhook-signature": sign(partner.webhook_secret, f"{event_id}.{timestamp}.{body}"),
        }
        status = self._sender.deliver(partner.id, headers, body)
        if status // 100 != 2 and retries < len(RETRY_DELAYS):
            self._jobs.schedule(
                RETRY_DELAYS[retries],
                lambda: self._attempt(partner, event_id, body, retries + 1),
            )


def sign(secret: str, content: str) -> str:
    """content is "<id>.<timestamp>.<body>", with the exact body you send."""
    key = base64.b64decode(secret.removeprefix("whsec_"))
    signature = hmac.digest(key, content.encode(), "sha256")
    return f"v1,{base64.b64encode(signature).decode()}"
