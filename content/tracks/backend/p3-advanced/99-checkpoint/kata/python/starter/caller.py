"""Who is calling. Written for you."""

from typing import Annotated

from errors import StatementsError
from fastapi import Depends, Header


def _current_user(x_user: Annotated[str | None, Header()] = None) -> str:
    if not x_user:
        raise StatementsError(401, "no authenticated user")
    return x_user


User = Annotated[str, Depends(_current_user)]
"""The type of a parameter that gets the X-User header, or ends the request with a 401."""
