"""The rules of short links, with the links in memory."""

from links import Link


class Shortener:
    def create(self, url: str | None, code: str | None = None) -> Link:
        """Stores a new link, with a random code when none is given."""
        raise NotImplementedError("TODO: check the url and the code, and store the link")

    def follow(self, code: str) -> str:
        """Counts one click and returns the target url."""
        raise NotImplementedError("TODO: count the click without losing any")

    def find(self, code: str) -> Link:
        raise NotImplementedError("TODO: the link, or LinkNotFound")

    def top(self, limit: int) -> list[Link]:
        """The most clicked links first; ties by code."""
        raise NotImplementedError("TODO: sort the links")
