"""Role-based access control with inheritance."""

from collections.abc import Iterable, Mapping, Set


class Rbac:
    """Roles grant permissions; a role also has every permission of the roles it inherits."""

    def __init__(
        self, permissions_by_role: Mapping[str, Set[str]], inherits: Mapping[str, Set[str]]
    ) -> None:
        raise NotImplementedError("todo ")

    def allows(self, roles: Iterable[str], permission: str) -> bool:
        """True if any of the roles grants the permission."""
        raise NotImplementedError("todo ")
