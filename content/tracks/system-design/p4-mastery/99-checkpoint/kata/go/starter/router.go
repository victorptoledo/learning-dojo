package cells

// Router sends each tenant to its shuffle shard, with the last good map of the control plane.
type Router struct{}

// NewRouter starts from a map, without calling the control plane.
func NewRouter(initial CellMap, controlPlane ControlPlane, cells map[string]Cell) (*Router, error) {
	panic("todo router")
}

// Map is the map in use.
func (r *Router) Map() CellMap {
	panic("todo map")
}

// Refresh installs the control plane's map if it is newer and valid.
func (r *Router) Refresh() bool {
	panic("todo refresh")
}

// RejectedMaps counts the newer maps that were not valid.
func (r *Router) RejectedMaps() int {
	panic("todo rejected maps")
}

// ShardOf returns the tenant's cells, in the order in which they are tried.
func (r *Router) ShardOf(tenant string) []string {
	panic("todo shard of a tenant")
}

// Probe checks every cell of the map and ejects the unhealthy ones, unless they are most of them.
func (r *Router) Probe() {
	panic("todo probe")
}

// Panicking tells whether the last probe found most of the cells unhealthy.
func (r *Router) Panicking() bool {
	panic("todo panicking")
}

// Ejected returns the ejected cells, sorted by name.
func (r *Router) Ejected() []string {
	panic("todo ejected")
}

// Route serves the request from its tenant's shard, or sheds it.
func (r *Router) Route(request Request) Response {
	panic("todo route")
}
