from collections.abc import Mapping

from cells import (
    Cell,
    CellDownError,
    CellMap,
    ControlPlane,
    ControlPlaneDownError,
    Outcome,
    Priority,
    Request,
    Response,
)
from hashing import hash64


class CellRouter:
    """Sends each tenant to its shuffle shard, with the last good map of the control plane."""

    def __init__(
        self, initial: CellMap, control_plane: ControlPlane, cells: Mapping[str, Cell]
    ) -> None:
        self._control_plane = control_plane
        self._cells = dict(cells)
        if not self._valid(initial):
            raise ValueError("the initial cell map is not valid")
        self._map = initial
        self._ejected: set[str] = set()
        self._panicking = False
        self._rejected_maps = 0

    def map(self) -> CellMap:
        """The map in use."""
        return self._map

    def refresh(self) -> bool:
        """Installs the control plane's map if it is newer and valid."""
        try:
            latest = self._control_plane.latest()
        except ControlPlaneDownError:
            return False
        if latest.version <= self._map.version:
            return False
        if not self._valid(latest):
            self._rejected_maps += 1
            return False
        self._map = latest
        self._ejected.intersection_update(latest.cells)
        return True

    def rejected_maps(self) -> int:
        """How many newer maps were not valid."""
        return self._rejected_maps

    def shard_of(self, tenant: str) -> list[str]:
        """The tenant's cells, in the order in which they are tried."""
        ranked = sorted(self._map.cells, key=lambda cell: (hash64(f"{tenant}|{cell}"), cell))
        return ranked[: self._map.shard_size]

    def probe(self) -> None:
        """Checks every cell of the map and ejects the unhealthy ones, unless they are most."""
        unhealthy = {name for name in self._map.cells if not self._healthy(name)}
        self._panicking = len(unhealthy) * 2 > len(self._map.cells)
        self._ejected = set() if self._panicking else unhealthy

    def panicking(self) -> bool:
        return self._panicking

    def ejected(self) -> list[str]:
        """The ejected cells, sorted by name."""
        return sorted(self._ejected)

    def route(self, request: Request) -> Response:
        """Serves the request from its tenant's shard, or sheds it."""
        shard = self.shard_of(request.tenant)
        available = [cell for cell in shard if cell not in self._ejected]
        if self._panicking:
            shed = request.priority != Priority.CRITICAL
        else:
            shed = len(available) < len(shard) and request.priority == Priority.BATCH
        if shed:
            return Response(Outcome.SHED)
        for name in available:
            try:
                return Response(Outcome.SERVED, name, self._cells[name].handle(request))
            except CellDownError:
                continue  # the next cell of the shard, never one outside it
        return Response(Outcome.UNAVAILABLE)

    def _healthy(self, name: str) -> bool:
        try:
            return self._cells[name].ping()
        except CellDownError:
            return False

    def _valid(self, candidate: CellMap) -> bool:
        names = set(candidate.cells)
        return (
            candidate.version >= 1
            and len(names) == len(candidate.cells)
            and names <= self._cells.keys()
            and 1 <= candidate.shard_size <= len(names)
        )
