package saga

import (
	"dojo/travel/memory"
	"dojo/travel/suppliers"
	"dojo/travel/trip"
)

// NewInMemory saves the caller from choosing where trips are kept.
func NewInMemory(bus suppliers.CommandBus, publish func(trip.Event), deadLetters suppliers.DeadLetterChannel) *Saga {
	return New(memory.NewTrips(), bus, publish, deadLetters)
}
