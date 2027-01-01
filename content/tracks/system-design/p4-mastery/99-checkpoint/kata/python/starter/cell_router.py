from collections.abc import Mapping

from cells import Cell, CellMap, ControlPlane, Request, Response


class CellRouter:
    """Sends each tenant to its shuffle shard, with the last good map of the control plane."""

    def __init__(
        self, initial: CellMap, control_plane: ControlPlane, cells: Mapping[str, Cell]
    ) -> None:
        raise NotImplementedError("todo cell router")

    def map(self) -> CellMap:
        """The map in use."""
        raise NotImplementedError("todo map")

    def refresh(self) -> bool:
        """Installs the control plane's map if it is newer and valid."""
        raise NotImplementedError("todo refresh")

    def rejected_maps(self) -> int:
        """How many newer maps were not valid."""
        raise NotImplementedError("todo rejected maps")

    def shard_of(self, tenant: str) -> list[str]:
        """The tenant's cells, in the order in which they are tried."""
        raise NotImplementedError("todo shard of a tenant")

    def probe(self) -> None:
        """Checks every cell of the map and ejects the unhealthy ones, unless they are most."""
        raise NotImplementedError("todo probe")

    def panicking(self) -> bool:
        raise NotImplementedError("todo panicking")

    def ejected(self) -> list[str]:
        """The ejected cells, sorted by name."""
        raise NotImplementedError("todo ejected")

    def route(self, request: Request) -> Response:
        """Serves the request from its tenant's shard, or sheds it."""
        raise NotImplementedError("todo route")
