"""Authentication, written for you and correct: every request needs "Authorization: Bearer <key>".
Give an endpoint a parameter `tenant: Tenant` to get the tenant of the key."""

from typing import Annotated

from fastapi import Depends, Request


class Unauthorized(Exception):
    """The key is missing or unknown; problems.py answers it."""


def tenant_of(request: Request) -> str:
    scheme, _, key = request.headers.get("Authorization", "").partition(" ")
    tenants = request.app.state.tenants
    tenant = tenants.authenticate(key.strip()) if scheme == "Bearer" else None
    if tenant is None:
        raise Unauthorized
    return tenant


Tenant = Annotated[str, Depends(tenant_of)]
