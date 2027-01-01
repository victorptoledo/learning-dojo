package cells_test

import (
	"fmt"
	"maps"
	"slices"
	"testing"

	"dojo/cells"
)

// world is a router over the cells c1, c2, ... and the fakes behind it.
type world struct {
	*cells.Router
	t       *testing.T
	names   []string
	fakes   map[string]*fakeCell
	all     map[string]cells.Cell
	control *fakeControlPlane
}

func newWorld(t *testing.T, count, shardSize, spare int) world {
	t.Helper()
	w := world{t: t, fakes: map[string]*fakeCell{}, all: map[string]cells.Cell{}, control: &fakeControlPlane{}}
	for i := 1; i <= count+spare; i++ {
		name := fmt.Sprintf("c%d", i)
		w.names = append(w.names, name)
		w.fakes[name] = &fakeCell{name: name}
		w.all[name] = w.fakes[name]
	}
	router, err := cells.NewRouter(cellMap(1, shardSize, w.names[:count]...), w.control, w.all)
	if err != nil {
		t.Fatalf("NewRouter failed: %v", err)
	}
	w.Router = router
	return w
}

func cellMap(version, shardSize int, names ...string) cells.CellMap {
	return cells.CellMap{Version: version, Cells: names, ShardSize: shardSize}
}

func (w world) wantRefresh(next cells.CellMap, want bool) {
	w.t.Helper()
	w.control.next = &next
	if got := w.Refresh(); got != want {
		w.t.Errorf("Refresh with %+v = %v, want %v", next, got, want)
	}
}

func (w world) wantRoute(tenant string, priority cells.Priority, outcome cells.Outcome, cell string) {
	w.t.Helper()
	want := cells.Response{Outcome: outcome, Cell: cell}
	if outcome == cells.Served {
		want.Body = cell + ":x"
	}
	if got := w.Route(cells.Request{Tenant: tenant, Priority: priority, Body: "x"}); got != want {
		w.t.Errorf("Route(%s, %s) = %+v, want %+v", tenant, priority, got, want)
	}
}

func (w world) wantEjected(want ...string) {
	w.t.Helper()
	if got := w.Ejected(); !slices.Equal(got, want) {
		w.t.Errorf("Ejected() = %v, want %v", got, want)
	}
}

func sorted(names []string) []string { return slices.Sorted(slices.Values(names)) }

func TestTheInitialMapMustBeValid(t *testing.T) {
	w := newWorld(t, 4, 2, 0)
	for _, bad := range []cells.CellMap{
		cellMap(0, 2, w.names...),
		cellMap(1, 1),
		cellMap(1, 1, "c1", "c1"),
		cellMap(1, 1, "c1", "c9"),
		cellMap(1, 0, w.names...),
		cellMap(1, 5, w.names...),
	} {
		if _, err := cells.NewRouter(bad, w.control, w.all); err == nil {
			t.Errorf("the map %+v was accepted", bad)
		}
	}
	if router, err := cells.NewRouter(cellMap(3, 4, w.names...), w.control, w.all); err != nil || router.Map().Version != 3 {
		t.Errorf("a valid map was refused: %v", err)
	}
	if w.control.calls != 0 {
		t.Error("a router starts without the control plane")
	}
}

func TestAShardIsTheCellsWithTheLowestScoreForTheTenant(t *testing.T) {
	w := newWorld(t, 8, 3, 0)
	for i := range 200 {
		tenant := fmt.Sprintf("tenant-%d", i)
		scores := map[uint64]string{}
		for _, name := range w.names {
			scores[cells.Hash64(tenant+"|"+name)] = name
		}
		var want []string
		for _, score := range slices.Sorted(maps.Keys(scores))[:3] {
			want = append(want, scores[score])
		}
		if got := w.ShardOf(tenant); !slices.Equal(got, want) {
			t.Fatalf("ShardOf(%q) = %v, want %v", tenant, got, want)
		}
	}
	if !slices.Equal(w.Map().Cells, w.names) {
		t.Errorf("ShardOf changed the map: %v", w.Map().Cells)
	}
}

func TestANewCellOnlyTakesTenantsOntoItself(t *testing.T) {
	w := newWorld(t, 8, 2, 1)
	var before [500][]string
	for i := range before {
		before[i] = w.ShardOf(fmt.Sprint("t", i))
	}
	w.wantRefresh(cellMap(2, 2, w.names...), true)
	moved := 0
	for i, old := range before {
		for _, cell := range w.ShardOf(fmt.Sprint("t", i)) {
			if slices.Contains(old, cell) {
				continue
			}
			moved++
			if cell != "c9" {
				t.Errorf("t%d gained %s, it may only gain c9", i, cell)
			}
		}
	}
	if moved <= 50 || moved >= 180 {
		t.Errorf("about 2 in 9 tenants get the new cell, got %d of 500", moved)
	}
}

func TestOnlyANewerValidMapReplacesTheOneInUse(t *testing.T) {
	w := newWorld(t, 4, 2, 0)
	w.wantRefresh(w.Map(), false)
	w.wantRefresh(cellMap(0, 1, "c1"), false)
	if w.RejectedMaps() != 0 {
		t.Error("old maps are ignored, not counted as rejected")
	}
	w.wantRefresh(cellMap(5, 1, "c1", "c7"), false)
	w.wantRefresh(cellMap(6, 3, "c1", "c2"), false)
	w.wantRefresh(cellMap(7, 1), false)
	w.wantRefresh(cellMap(8, 1, "c2", "c2", "c3"), false)
	if w.RejectedMaps() != 4 || w.Map().Version != 1 {
		t.Errorf("%d maps rejected, version %d in use; want 4 and 1", w.RejectedMaps(), w.Map().Version)
	}
	w.wantRefresh(cellMap(9, 2, "c1", "c2", "c3"), true)
	if w.Map().Version != 9 {
		t.Errorf("version %d in use, want 9", w.Map().Version)
	}
}

func TestTheDataPlaneDoesNotNeedTheControlPlane(t *testing.T) {
	w := newWorld(t, 6, 2, 0)
	if w.Refresh() {
		t.Error("Refresh = true while the control plane is down")
	}
	for i := range 100 {
		tenant := fmt.Sprint("t", i)
		w.wantRoute(tenant, cells.Normal, cells.Served, w.ShardOf(tenant)[0])
	}
	w.Probe()
	if w.control.calls != 1 {
		t.Error("routing and probing never call the control plane")
	}
}

func TestAFailingCellIsSkippedWithinTheShard(t *testing.T) {
	w := newWorld(t, 8, 2, 0)
	shard := w.ShardOf("acme")
	w.fakes[shard[0]].down = true
	w.wantRoute("acme", cells.Normal, cells.Served, shard[1])
	w.fakes[shard[1]].down = true
	w.wantRoute("acme", cells.Normal, cells.Unavailable, "")
	for name, fake := range w.fakes {
		if fake.handled > 0 && !slices.Contains(shard, name) {
			t.Errorf("a request left its tenant's shard for %s", name)
		}
	}
}

func TestAPoisonTenantOnlyHurtsTenantsWithExactlyItsShard(t *testing.T) {
	w := newWorld(t, 8, 2, 0)
	evil := sorted(w.ShardOf("evil"))
	w.Route(cells.Request{Tenant: "evil", Priority: cells.Critical, Body: "poison"})
	w.Probe()
	w.wantEjected(evil...)
	unavailable := 0
	for i := range 1000 {
		tenant := fmt.Sprint("t", i)
		healthy := slices.DeleteFunc(w.ShardOf(tenant), func(cell string) bool { return slices.Contains(evil, cell) })
		if len(healthy) == 0 {
			w.wantRoute(tenant, cells.Normal, cells.Unavailable, "")
			unavailable++
		} else {
			w.wantRoute(tenant, cells.Normal, cells.Served, healthy[0])
		}
	}
	if unavailable <= 10 || unavailable >= 80 {
		t.Errorf("about 1 in 28 tenants share the whole shard, got %d of 1000", unavailable)
	}
}

func TestEjectedCellsAreNotCalledAtAll(t *testing.T) {
	w := newWorld(t, 8, 2, 0)
	shard := w.ShardOf("acme")
	a, b := w.fakes[shard[0]], w.fakes[shard[1]]
	a.failsPing, b.failsPing = true, true
	w.Probe()
	w.wantRoute("acme", cells.Critical, cells.Unavailable, "")
	if a.handled+b.handled != 0 {
		t.Error("an ejected cell was called")
	}
	a.failsPing, b.failsPing = false, false
	w.Probe()
	w.wantEjected() // a cell that is healthy again comes back
	w.wantRoute("acme", cells.Normal, cells.Served, shard[0])
}

func TestAShardShortOfCellsShedsBatchWorkOnly(t *testing.T) {
	w := newWorld(t, 8, 2, 0)
	shard := w.ShardOf("acme")
	w.fakes[shard[0]].failsPing = true
	w.Probe()
	w.wantRoute("acme", cells.Batch, cells.Shed, "")
	if w.fakes[shard[1]].handled != 0 {
		t.Error("shed work costs the cells nothing")
	}
	w.wantRoute("acme", cells.Normal, cells.Served, shard[1])
	w.wantRoute("acme", cells.Critical, cells.Served, shard[1])
	for i := range 20 {
		tenant := fmt.Sprint("t", i)
		if other := w.ShardOf(tenant); !slices.Contains(other, shard[0]) {
			w.wantRoute(tenant, cells.Batch, cells.Served, other[0]) // a full shard keeps its batch work
		}
	}
}

func TestWhenMostCellsLookSickTheRouterTrustsNoneOfTheChecks(t *testing.T) {
	w := newWorld(t, 8, 2, 0)
	for _, name := range w.names[:5] {
		w.fakes[name].failsPing = true // the checker is wrong: the cells still serve
	}
	w.Probe()
	if !w.Panicking() {
		t.Error("5 of 8 unhealthy cells should mean panic")
	}
	w.wantEjected() // ejecting 5 of 8 cells would overload the other 3
	w.wantRoute("acme", cells.Critical, cells.Served, w.ShardOf("acme")[0])
	w.wantRoute("acme", cells.Normal, cells.Shed, "")
	w.wantRoute("acme", cells.Batch, cells.Shed, "")
	w.fakes["c5"].failsPing = false
	w.Probe()
	if w.Panicking() {
		t.Error("exactly half is still trusted")
	}
	w.wantEjected("c1", "c2", "c3", "c4")
}

func TestACellRemovedFromTheMapIsNoLongerEjectedOrProbed(t *testing.T) {
	w := newWorld(t, 4, 1, 0)
	w.fakes["c3"].failsPing = true
	w.Probe()
	w.wantEjected("c3")
	w.wantRefresh(cellMap(2, 1, "c1", "c2", "c4"), true)
	w.wantEjected()
	w.Probe()
	if w.fakes["c3"].pings != 1 {
		t.Error("only the cells of the map are checked")
	}
}

func TestTwoRoutersShareNothing(t *testing.T) {
	first, second := newWorld(t, 4, 1, 0), newWorld(t, 4, 1, 0)
	first.fakes["c1"].failsPing = true
	first.Probe()
	first.wantRefresh(cellMap(2, 1), false)
	first.wantEjected("c1")
	second.wantEjected()
	if first.RejectedMaps() != 1 || second.RejectedMaps() != 0 {
		t.Errorf("rejected %d and %d maps, want 1 and 0", first.RejectedMaps(), second.RejectedMaps())
	}
}
