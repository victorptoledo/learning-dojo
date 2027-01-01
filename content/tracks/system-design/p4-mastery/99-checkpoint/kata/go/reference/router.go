package cells

import (
	"cmp"
	"errors"
	"maps"
	"slices"
)

// Router sends each tenant to its shuffle shard, with the last good map of the control plane.
type Router struct {
	controlPlane ControlPlane
	cells        map[string]Cell
	current      CellMap
	ejected      map[string]bool
	panicking    bool
	rejectedMaps int
}

// NewRouter starts from a map, without calling the control plane.
func NewRouter(initial CellMap, controlPlane ControlPlane, cells map[string]Cell) (*Router, error) {
	r := &Router{controlPlane: controlPlane, cells: maps.Clone(cells), current: initial}
	if !r.valid(initial) {
		return nil, errors.New("the initial cell map is not valid")
	}
	return r, nil
}

// Map is the map in use.
func (r *Router) Map() CellMap {
	return r.current
}

// Refresh installs the control plane's map if it is newer and valid.
func (r *Router) Refresh() bool {
	latest, err := r.controlPlane.Latest()
	if err != nil || latest.Version <= r.current.Version {
		return false
	}
	if !r.valid(latest) {
		r.rejectedMaps++
		return false
	}
	r.current = latest
	maps.DeleteFunc(r.ejected, func(cell string, _ bool) bool { return !slices.Contains(latest.Cells, cell) })
	return true
}

// RejectedMaps counts the newer maps that were not valid.
func (r *Router) RejectedMaps() int {
	return r.rejectedMaps
}

// ShardOf returns the tenant's cells, in the order in which they are tried.
func (r *Router) ShardOf(tenant string) []string {
	ranked := slices.Clone(r.current.Cells)
	slices.SortFunc(ranked, func(a, b string) int {
		return cmp.Or(cmp.Compare(Hash64(tenant+"|"+a), Hash64(tenant+"|"+b)), cmp.Compare(a, b))
	})
	return ranked[:r.current.ShardSize]
}

// Probe checks every cell of the map and ejects the unhealthy ones, unless they are most of them.
func (r *Router) Probe() {
	unhealthy := map[string]bool{}
	for _, name := range r.current.Cells {
		if r.cells[name].Ping() != nil {
			unhealthy[name] = true
		}
	}
	r.panicking = len(unhealthy)*2 > len(r.current.Cells)
	if r.panicking {
		clear(unhealthy)
	}
	r.ejected = unhealthy
}

// Panicking tells whether the last probe found most of the cells unhealthy.
func (r *Router) Panicking() bool {
	return r.panicking
}

// Ejected returns the ejected cells, sorted by name.
func (r *Router) Ejected() []string {
	return slices.Sorted(maps.Keys(r.ejected))
}

// Route serves the request from its tenant's shard, or sheds it.
func (r *Router) Route(request Request) Response {
	shard := r.ShardOf(request.Tenant)
	available := slices.DeleteFunc(slices.Clone(shard), func(cell string) bool { return r.ejected[cell] })
	degraded := len(available) < len(shard)
	if r.panicking && request.Priority != Critical || degraded && request.Priority == Batch {
		return Response{Outcome: Shed}
	}
	for _, name := range available {
		body, err := r.cells[name].Handle(request)
		if err != nil {
			continue // the next cell of the shard, never one outside it
		}
		return Response{Served, name, body}
	}
	return Response{Outcome: Unavailable}
}

func (r *Router) valid(m CellMap) bool {
	seen := map[string]bool{}
	for _, name := range m.Cells {
		if _, known := r.cells[name]; !known || seen[name] {
			return false
		}
		seen[name] = true
	}
	return m.Version >= 1 && m.ShardSize >= 1 && m.ShardSize <= len(m.Cells)
}
