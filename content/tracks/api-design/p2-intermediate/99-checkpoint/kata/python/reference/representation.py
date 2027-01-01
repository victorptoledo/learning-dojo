"""What both versions do in the same way."""

from typing import Annotated

from fastapi import Header, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel

IfNoneMatch = Annotated[str | None, Header()]


def represent(
    body: BaseModel, headers: dict[str, str], if_none_match: str | None = None, status: int = 200
) -> Response:
    """The body as JSON, or a 304 when the client already has it. `headers` has the ETag."""
    if if_none_match is not None:
        known = {tag.strip().removeprefix("W/") for tag in if_none_match.split(",")}
        if not known.isdisjoint({"*", headers["ETag"]}):
            return Response(status_code=304, headers=headers)
    return JSONResponse(body.model_dump(by_alias=True, mode="json"), status, headers)
