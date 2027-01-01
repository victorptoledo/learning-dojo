"""The links and what can go wrong with them. Written for you."""

from pydantic import BaseModel, ConfigDict


class NewLink(BaseModel):
    """POST /links: the target url, and an optional custom code."""

    url: str | None = None
    code: str | None = None


class Link(BaseModel):
    """A short link: `/code` redirects to `url`."""

    model_config = ConfigDict(frozen=True)

    code: str
    url: str
    clicks: int = 0


class LinkError(Exception):
    """An error with the status of its answer."""

    status = 400


class InvalidUrl(LinkError):
    def __init__(self, url: str | None) -> None:
        super().__init__(f"not an http(s) url: {url}")


class InvalidCode(LinkError):
    def __init__(self, code: str) -> None:
        super().__init__(f"codes are 3 to 20 letters, digits or dashes: {code}")


class CodeTaken(LinkError):
    status = 409

    def __init__(self, code: str) -> None:
        super().__init__(f"code {code} is taken")


class LinkNotFound(LinkError):
    status = 404

    def __init__(self, code: str) -> None:
        super().__init__(f"no link {code}")
