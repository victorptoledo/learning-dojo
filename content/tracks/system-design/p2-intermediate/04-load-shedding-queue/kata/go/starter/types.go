package shedding

// Priority tells which work goes first when there is too much of it.
type Priority int

const (
	// Critical work (checkout, login) is kept.
	Critical Priority = iota
	// Sheddable work (prefetch, batch) goes first.
	Sheddable
)

// Stats are counters since the queue was created.
type Stats struct{ Accepted, Rejected, Shed, Expired, Served int }
