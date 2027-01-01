"""The errors of the API. Written for you."""

from datetime import timedelta


class StatementsError(Exception):
    """An error with the status of its answer."""

    def __init__(self, status: int, message: str, retry_after: timedelta | None = None) -> None:
        super().__init__(message)
        self.status = status
        self.retry_after = retry_after


def account_not_found() -> StatementsError:
    """The same answer whether the account does not exist or belongs to someone else."""
    return StatementsError(404, "account not found")


def bad_request(message: str) -> StatementsError:
    return StatementsError(400, message)


def rates_unavailable(retry_after: timedelta) -> StatementsError:
    """503 with a Retry-After header in seconds."""
    return StatementsError(503, "exchange rates are unavailable", retry_after)
