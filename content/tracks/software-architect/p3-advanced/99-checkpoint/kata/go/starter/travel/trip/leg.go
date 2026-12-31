// Package trip is the domain: a trip and its reservations.
package trip

// Leg is one part of a trip, booked with its own supplier. Do not change it.
type Leg string

const (
	Flight Leg = "flight"
	Hotel  Leg = "hotel"
	Car    Leg = "car"
)

// Status is where a trip stands. Do not change it.
type Status string

const (
	Pending   Status = "pending"
	Booked    Status = "confirmed"
	CalledOff Status = "cancelled"
)
