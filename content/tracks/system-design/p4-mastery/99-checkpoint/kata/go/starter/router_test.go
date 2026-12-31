package cells_test

import (
	"slices"
	"testing"

	"dojo/cells"
)

func newSmallRouter(t *testing.T) (*cells.Router, map[string]*fakeCell) {
	t.Helper()
	names := []string{"c1", "c2", "c3", "c4"}
	fakes, all := map[string]*fakeCell{}, map[string]cells.Cell{}
	for _, name := range names {
		fakes[name] = &fakeCell{name: name}
		all[name] = fakes[name]
	}
	router, err := cells.NewRouter(cells.CellMap{Version: 1, Cells: names, ShardSize: 2}, &fakeControlPlane{}, all)
	if err != nil {
		t.Fatal(err)
	}
	return router, fakes
}

func TestATenantIsServedByTheFirstCellOfItsShard(t *testing.T) {
	router, _ := newSmallRouter(t)
	first := router.ShardOf("acme")[0]
	got := router.Route(cells.Request{Tenant: "acme", Priority: cells.Normal, Body: "hello"})
	if want := (cells.Response{Outcome: cells.Served, Cell: first, Body: first + ":hello"}); got != want {
		t.Errorf("Route = %+v, want %+v", got, want)
	}
}

func TestAPoisonRequestOnlyTakesDownItsOwnShard(t *testing.T) {
	router, fakes := newSmallRouter(t)
	got := router.Route(cells.Request{Tenant: "evil", Priority: cells.Normal, Body: "poison"})
	if got != (cells.Response{Outcome: cells.Unavailable}) {
		t.Errorf("Route = %+v, want unavailable", got)
	}
	shard := router.ShardOf("evil")
	for name, cell := range fakes {
		if cell.down != slices.Contains(shard, name) {
			t.Errorf("%s down = %v; the shard is %v", name, cell.down, shard)
		}
	}
}

func TestTheRouterKeepsItsMapWhenTheControlPlaneIsDown(t *testing.T) {
	router, _ := newSmallRouter(t)
	if router.Refresh() || router.Map().Version != 1 {
		t.Errorf("the map in use is %+v", router.Map())
	}
}
