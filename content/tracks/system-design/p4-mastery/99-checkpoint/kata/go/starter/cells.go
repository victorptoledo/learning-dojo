package cells

// Priority is how much a request matters when capacity is short.
type Priority string

const (
	Critical Priority = "critical"
	Normal   Priority = "normal"
	Batch    Priority = "batch"
)

// Outcome is what happened to a request.
type Outcome string

const (
	// Served means that a cell of the tenant's shard answered.
	Served Outcome = "served"
	// Shed means dropped on purpose, to protect a shard that is short of cells.
	Shed Outcome = "shed"
	// Unavailable means that no cell of the tenant's shard could answer.
	Unavailable Outcome = "unavailable"
)

// Request is one call of a tenant.
type Request struct {
	Tenant   string
	Priority Priority
	Body     string
}

// Response is the result of routing one request; Cell and Body are empty unless it was served.
type Response struct {
	Outcome    Outcome
	Cell, Body string
}

// CellMap is what the control plane publishes: the version only goes up.
type CellMap struct {
	Version   int
	Cells     []string
	ShardSize int
}

// Cell is a full, independent copy of the service serving part of the tenants.
type Cell interface {
	// Handle returns the response body, or an error when the cell cannot serve (it crashed,
	// timed out or refused the connection).
	Handle(Request) (string, error)
	// Ping returns nil when the cell is healthy.
	Ping() error
}

// ControlPlane publishes cell maps. It is not on the request path.
type ControlPlane interface {
	// Latest returns the newest map, or an error when the control plane cannot answer.
	Latest() (CellMap, error)
}
