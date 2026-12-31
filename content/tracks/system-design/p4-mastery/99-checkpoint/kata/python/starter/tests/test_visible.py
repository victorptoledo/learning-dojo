import pytest
from cell_router import CellRouter
from cells import CellMap, Outcome, Priority, Request, Response
from fakes import FakeCell, FakeControlPlane

NAMES = ("c1", "c2", "c3", "c4")


@pytest.fixture
def cells() -> dict[str, FakeCell]:
    return {name: FakeCell(name) for name in NAMES}


@pytest.fixture
def router(cells: dict[str, FakeCell]) -> CellRouter:
    return CellRouter(CellMap(1, NAMES, 2), FakeControlPlane(), cells)


def test_a_tenant_is_served_by_the_first_cell_of_its_shard(router):
    first, _ = router.shard_of("acme")
    response = router.route(Request("acme", Priority.NORMAL, "hello"))
    assert response == Response(Outcome.SERVED, first, f"{first}:hello")


def test_a_poison_request_only_takes_down_its_own_shard(router, cells):
    response = router.route(Request("evil", Priority.NORMAL, "poison"))
    assert response == Response(Outcome.UNAVAILABLE)
    assert {name for name, cell in cells.items() if cell.down} == set(router.shard_of("evil"))


def test_the_router_keeps_its_map_when_the_control_plane_is_down(router):
    assert router.refresh() is False
    assert router.map().version == 1
