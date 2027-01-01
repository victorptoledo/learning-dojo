package trip

// Trip is a trip and its reservations. Anyone can change anything.
type Trip struct {
	ID, Traveller string
	Legs          []Leg
	Confirmations map[Leg]string
	Status        Status
}

// Apply records a supplier's answer straight on the trip.
func (t *Trip) Apply(leg Leg, reserved bool, detail string) {
	if !reserved {
		t.Status = CalledOff
		return
	}
	t.Confirmations[leg] = detail
	if len(t.Confirmations) == len(t.Legs) {
		t.Status = Booked
	}
}
