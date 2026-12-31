package trip

// Event is what happened to a trip, for whoever listens. The unexported method keeps other
// packages from adding events.
type Event interface {
	isEvent()
}

type Confirmed struct {
	TripID ID
}

type Cancelled struct {
	TripID ID
	Reason string
}

func (Confirmed) isEvent() {}
func (Cancelled) isEvent() {}
