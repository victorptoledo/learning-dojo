package window

// Window answers questions about the events of the last windowMillis milliseconds in O(1).
type Window struct{}

// New returns an empty window with its clock at 0.
func New(windowMillis int64) (*Window, error) {
	panic("todo new")
}

// Record moves the clock to the timestamp and adds an event.
func (w *Window) Record(timestamp int64, user string, latencyMs int) error {
	panic("todo record")
}

// AdvanceTo moves the clock forward and drops the events that left the window.
func (w *Window) AdvanceTo(now int64) error {
	panic("todo advance to")
}

// Now is the clock.
func (w *Window) Now() int64 {
	panic("todo now")
}

// Count is the number of events in the window.
func (w *Window) Count() int {
	panic("todo count")
}

// DistinctUsers is the number of users with at least one event in the window.
func (w *Window) DistinctUsers() int {
	panic("todo distinct users")
}

// CountFor is the number of the user's events in the window.
func (w *Window) CountFor(user string) int {
	panic("todo count for a user")
}

// MaxLatency is the largest latency in the window; ok is false when the window is empty.
func (w *Window) MaxLatency() (latency int, ok bool) {
	panic("todo max latency")
}

// AverageLatency is the mean latency in the window; ok is false when the window is empty.
func (w *Window) AverageLatency() (latency float64, ok bool) {
	panic("todo average latency")
}
