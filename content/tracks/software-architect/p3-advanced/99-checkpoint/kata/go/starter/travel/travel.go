// Package travel is the composition root: the only package that knows where trips are kept.
package travel

import (
	"dojo/travel/memory"
	"dojo/travel/saga"
	"dojo/travel/suppliers"
)

func New(bus suppliers.CommandBus) *saga.Saga {
	return saga.New(memory.NewTrips(), bus)
}
