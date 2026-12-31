// Package suppliers holds the messages to and from the suppliers. Do not change it.
package suppliers

import (
	"dojo/travel/trip"
)

type Action string

const (
	Reserve Action = "reserve"
	Release Action = "release"
)

// Command tells one supplier to reserve or release the trip's leg.
type Command struct {
	Action Action
	TripID string
	Leg    trip.Leg
}

// Reply is a supplier's answer to a Reserve command, delivered at least once: the same message
// (same MessageID) can arrive twice. Detail is the confirmation code when Reserved is true, and
// the reason otherwise.
type Reply struct {
	MessageID, TripID string
	Leg               trip.Leg
	Reserved          bool
	Detail            string
}

// CommandBus is the channel to the suppliers.
type CommandBus func(Command)

// DeadLetterChannel is where replies that cannot be processed go, so a person can look at them.
type DeadLetterChannel func(reply Reply, reason string)
