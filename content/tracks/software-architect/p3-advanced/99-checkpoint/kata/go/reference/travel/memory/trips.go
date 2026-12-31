// Package memory keeps trips in memory.
package memory

import (
	"dojo/travel/trip"
)

type Trips struct {
	trips map[trip.ID]*trip.Trip
}

func NewTrips() *Trips {
	return &Trips{trips: map[trip.ID]*trip.Trip{}}
}

func (t *Trips) Save(saved *trip.Trip) {
	t.trips[saved.ID()] = saved
}

func (t *Trips) Find(id trip.ID) (*trip.Trip, bool) {
	found, ok := t.trips[id]
	return found, ok
}
