"""The library's public API: two old names kept for compatibility."""

from deprecation import deprecated


def get_user(user_id: int) -> dict[str, object]:
    """Return the user with this id."""
    return {"id": user_id, "name": f"user-{user_id}"}


@deprecated("fetch_user is deprecated, use get_user")
def fetch_user(user_id: int) -> dict[str, object]:
    """Return the user with this id (old name)."""
    return get_user(user_id)


class Client:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url


@deprecated("LegacyClient is deprecated, use Client")
class LegacyClient(Client):
    """The old client, kept for compatibility."""
