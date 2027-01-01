package feed

import (
	"errors"
	"fmt"
	"slices"
	"sync"
	"time"
)

// Event is something that happened in the shop. Events can arrive late, so IDs and times disagree.
type Event struct {
	ID         int64     `json:"id"`
	Type       string    `json:"type"`
	Subject    string    `json:"subject"`
	OccurredAt time.Time `json:"occurredAt"`
}

// ErrInvalidCursor is a cursor that cannot be decoded, was tampered with, or belongs to another
// query. Wrap it to say which.
var ErrInvalidCursor = errors.New("invalid cursor")

// ParameterError is a query parameter with a value the API does not accept.
type ParameterError struct{ Parameter, Message string }

func (e ParameterError) Error() string { return e.Message }

// Store is the event log, in memory. Written for you.
type Store struct {
	mu     sync.Mutex
	events []Event
}

// NewStore returns a store with 50 events (IDs 1 to 50) of three types; their times are shuffled
// and some are equal, as with events that arrive late.
func NewStore() *Store {
	types := []string{"order.created", "order.paid", "order.shipped"}
	start := time.Date(2026, time.May, 1, 8, 0, 0, 0, time.UTC)
	store := &Store{}
	for i := 1; i <= 50; i++ {
		store.events = append(store.events, Event{
			ID:         int64(i),
			Type:       types[i%3],
			Subject:    fmt.Sprintf("order-%d", 1000+i),
			OccurredAt: start.Add(time.Duration(i*7%50/2) * time.Minute),
		})
	}
	return store
}

// All returns every event, in insertion order. Ordering and paging are the API's job.
func (s *Store) All() []Event {
	s.mu.Lock()
	defer s.mu.Unlock()
	return slices.Clone(s.events)
}

// Append adds a new event that happens now: it is the newest of all.
func (s *Store) Append(eventType, subject string) Event {
	s.mu.Lock()
	defer s.mu.Unlock()
	event := Event{ID: int64(len(s.events)) + 1, Type: eventType, Subject: subject, OccurredAt: time.Now().UTC()}
	s.events = append(s.events, event)
	return event
}
