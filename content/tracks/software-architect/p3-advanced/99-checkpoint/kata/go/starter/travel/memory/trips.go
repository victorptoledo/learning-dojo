// Package memory keeps trips in memory.
package memory

import (
	"dojo/travel/trip"
)

type Trips struct {
	trips map[string]*trip.Trip
}

func NewTrips() *Trips {
	return &Trips{trips: map[string]*trip.Trip{}}
}

func (t *Trips) Save(saved *trip.Trip) {
	t.trips[saved.ID] = saved
}

func (t *Trips) Find(id string) *trip.Trip {
	return t.trips[id]
}
