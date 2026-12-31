import pytest
from cell_router import CellRouter
from cells import CellMap, Outcome, Priority, Request, Response
from fakes import FakeCell, FakeControlPlane
from hashing import hash64


class World:
    """A router over the cells c1, c2, ... and the fakes behind it."""

    def __init__(self, count: int, shard_size: int, spare: int = 0) -> None:
        names = [f"c{i}" for i in range(1, count + spare + 1)]
        self.cells = {name: FakeCell(name) for name in names}
        self.control = FakeControlPlane()
        self.router = CellRouter(
            CellMap(1, tuple(names[:count]), shard_size), self.control, self.cells
        )

    def send(self, tenant: str, priority: Priority = Priority.NORMAL, body: str = "x") -> Response:
        return self.router.route(Request(tenant, priority, body))


def test_the_initial_map_must_be_valid():
    names = ("c1", "c2", "c3", "c4")
    cells = {name: FakeCell(name) for name in names}
    control = FakeControlPlane()
    for bad in [
        CellMap(0, names, 2),
        CellMap(1, (), 1),
        CellMap(1, ("c1", "c1"), 1),
        CellMap(1, ("c1", "c9"), 1),
        CellMap(1, names, 0),
        CellMap(1, names, 5),
    ]:
        with pytest.raises(ValueError):
            CellRouter(bad, control, cells)
    assert CellRouter(CellMap(3, names, 4), control, cells).map().version == 3
    assert control.calls == 0, "a router starts without the control plane"


def test_a_shard_is_the_cells_with_the_lowest_score_for_the_tenant():
    router = World(8, 3).router
    for i in range(200):
        tenant = f"tenant-{i}"
        scores = sorted((hash64(f"{tenant}|c{c}"), f"c{c}") for c in range(1, 9))
        assert router.shard_of(tenant) == [cell for _, cell in scores[:3]]


def test_a_new_cell_only_takes_tenants_onto_itself():
    world = World(8, 2, spare=1)
    tenants = [f"t{i}" for i in range(500)]
    before = [set(world.router.shard_of(tenant)) for tenant in tenants]
    world.control.next = CellMap(2, tuple(world.cells), 2)
    assert world.router.refresh() is True
    added = [set(world.router.shard_of(t)) - old for t, old in zip(tenants, before, strict=True)]
    assert all(new <= {"c9"} for new in added), "a tenant may only gain c9"
    assert 50 < sum(map(len, added)) < 180, "about 2 in 9 tenants get the new cell"


def test_only_a_newer_valid_map_replaces_the_one_in_use():
    world = World(4, 2)
    router, original = world.router, world.router.map()
    for stale in (original, CellMap(0, ("c1",), 1)):
        world.control.next = stale
        assert router.refresh() is False
    assert router.rejected_maps() == 0, "old maps are ignored, not counted as rejected"
    for bad in [
        CellMap(5, ("c1", "c7"), 1),
        CellMap(6, ("c1", "c2"), 3),
        CellMap(7, (), 1),
        CellMap(8, ("c2", "c2", "c3"), 1),
    ]:
        world.control.next = bad
        assert router.refresh() is False, bad
    assert router.rejected_maps() == 4
    assert router.map() == original, "a bad push must not take the data plane down"
    world.control.next = CellMap(9, ("c1", "c2", "c3"), 2)
    assert router.refresh() is True
    assert router.map().version == 9


def test_the_data_plane_does_not_need_the_control_plane():
    world = World(6, 2)
    assert world.router.refresh() is False
    assert {world.send(f"t{i}").outcome for i in range(100)} == {Outcome.SERVED}
    world.router.probe()
    assert world.control.calls == 1, "routing and probing never call the control plane"


def test_a_failing_cell_is_skipped_within_the_shard():
    world = World(8, 2)
    first, second = world.router.shard_of("acme")
    world.cells[first].down = True
    assert world.send("acme") == Response(Outcome.SERVED, second, f"{second}:x")
    world.cells[second].down = True
    assert world.send("acme") == Response(Outcome.UNAVAILABLE)
    called = {name for name, cell in world.cells.items() if cell.handled}
    assert called == {first, second}, "a request never leaves its tenant's shard"


def test_a_poison_tenant_only_hurts_tenants_with_exactly_its_shard():
    world = World(8, 2)
    evil = set(world.router.shard_of("evil"))
    assert world.send("evil", Priority.CRITICAL, "poison").outcome == Outcome.UNAVAILABLE
    world.router.probe()
    assert world.router.ejected() == sorted(evil)
    unavailable = 0
    for i in range(1000):
        response = world.send(f"t{i}")
        if set(world.router.shard_of(f"t{i}")) == evil:
            assert response.outcome == Outcome.UNAVAILABLE
            unavailable += 1
        else:
            assert response.outcome == Outcome.SERVED
            assert response.cell not in evil
    assert 10 < unavailable < 80, "about 1 in 28 tenants share the whole shard"


def test_ejected_cells_are_not_called_at_all():
    world = World(8, 2)
    shard = [world.cells[name] for name in world.router.shard_of("acme")]
    for cell in shard:
        cell.fails_ping = True
    world.router.probe()
    assert world.send("acme", Priority.CRITICAL).outcome == Outcome.UNAVAILABLE
    assert [cell.handled for cell in shard] == [[], []]
    for cell in shard:
        cell.fails_ping = False
    world.router.probe()
    assert world.router.ejected() == [], "a cell that is healthy again comes back"
    assert world.send("acme").outcome == Outcome.SERVED


def test_a_shard_short_of_cells_sheds_batch_work_only():
    world = World(8, 2)
    first, second = world.router.shard_of("acme")
    world.cells[first].fails_ping = True
    world.router.probe()
    assert world.send("acme", Priority.BATCH) == Response(Outcome.SHED)
    assert world.cells[second].handled == [], "shed work costs the cells nothing"
    assert world.send("acme", Priority.NORMAL).cell == second
    assert world.send("acme", Priority.CRITICAL).cell == second
    untouched = next(t for t in map(str, range(1000)) if first not in world.router.shard_of(t))
    assert world.send(untouched, Priority.BATCH).outcome == Outcome.SERVED


def test_when_most_cells_look_sick_the_router_trusts_none_of_the_checks():
    world = World(8, 2)
    for i in range(1, 6):
        world.cells[f"c{i}"].fails_ping = True  # the checker is wrong: the cells still serve
    world.router.probe()
    assert world.router.panicking() is True
    assert world.router.ejected() == [], "ejecting 5 of 8 cells would overload the other 3"
    outcomes = [world.send("acme", priority).outcome for priority in Priority]
    assert outcomes == [Outcome.SERVED, Outcome.SHED, Outcome.SHED]
    world.cells["c5"].fails_ping = False
    world.router.probe()
    assert world.router.panicking() is False, "exactly half is still trusted"
    assert world.router.ejected() == ["c1", "c2", "c3", "c4"]


def test_a_cell_removed_from_the_map_is_no_longer_ejected_or_probed():
    world = World(4, 1)
    world.cells["c3"].fails_ping = True
    world.router.probe()
    assert world.router.ejected() == ["c3"]
    world.control.next = CellMap(2, ("c1", "c2", "c4"), 1)
    assert world.router.refresh() is True
    assert world.router.ejected() == []
    world.router.probe()
    assert world.cells["c3"].pings == 1, "only the cells of the map are checked"
    assert all("c3" not in world.router.shard_of(f"t{i}") for i in range(50))


def test_two_routers_share_nothing():
    first, second = World(4, 1), World(4, 1)
    first.cells["c1"].fails_ping = True
    first.router.probe()
    first.control.next = CellMap(2, (), 1)
    first.router.refresh()
    assert (first.router.ejected(), first.router.rejected_maps()) == (["c1"], 1)
    assert (second.router.ejected(), second.router.rejected_maps()) == ([], 0)
