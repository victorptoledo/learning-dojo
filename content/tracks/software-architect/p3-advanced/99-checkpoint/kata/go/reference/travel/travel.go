// Package travel is the composition root: the only package that knows where trips are kept.
package travel

import (
	"dojo/travel/memory"
	"dojo/travel/saga"
	"dojo/travel/suppliers"
	"dojo/travel/trip"
)

func New(bus suppliers.CommandBus, publish func(trip.Event), deadLetters suppliers.DeadLetterChannel) *saga.Saga {
	return saga.New(memory.NewTrips(), bus, publish, deadLetters)
}
