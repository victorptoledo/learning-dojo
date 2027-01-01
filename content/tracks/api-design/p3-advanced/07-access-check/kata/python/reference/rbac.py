"""Role-based access control with inheritance."""

from collections.abc import Iterable, Mapping, Set


class Rbac:
    """Roles grant permissions; a role also has every permission of the roles it inherits."""

    def __init__(
        self, permissions_by_role: Mapping[str, Set[str]], inherits: Mapping[str, Set[str]]
    ) -> None:

        def resolve(role: str, path: tuple[str, ...]) -> Set[str]:
            if role in path:
                raise ValueError(f"role inheritance cycle: {' -> '.join((*path, role))}")
            inherited = (resolve(parent, (*path, role)) for parent in inherits.get(role, ()))
            return frozenset(permissions_by_role.get(role, ())).union(*inherited)

        self._effective = {role: resolve(role, ()) for role in {*permissions_by_role, *inherits}}

    def allows(self, roles: Iterable[str], permission: str) -> bool:
        """True if any of the roles grants the permission."""
        granting = {permission, permission.partition(":")[0] + ":*"}
        return any(not granting.isdisjoint(self._effective.get(role, ())) for role in roles)
