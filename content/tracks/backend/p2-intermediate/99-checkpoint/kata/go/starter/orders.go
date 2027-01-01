package outbox

import (
	"errors"
	"time"
)

// Order is an order that was placed.
type Order struct {
	ID         int64
	Customer   string
	TotalCents int64
}

// NewOrder is the body of POST /orders.
type NewOrder struct {
	Customer   string `json:"customer"`
	TotalCents int64  `json:"totalCents"`
}

// MaxAttempts is how often an event may fail before it is dead.
const MaxAttempts = 3

// OutboxEvent is an event waiting to be published, written together with the change it describes.
type OutboxEvent struct {
	ID          int64
	EventID     string
	Type        string
	Payload     string
	PublishedAt time.Time // zero while it is not published
	Attempts    int
}

// Dead reports whether the event is parked for a human after MaxAttempts failures.
func (e OutboxEvent) Dead() bool { return e.Attempts >= MaxAttempts }

// Published returns the event as published at a time.
func (e OutboxEvent) Published(at time.Time) OutboxEvent {
	e.PublishedAt = at
	return e
}

// Failed returns the event with one more failed attempt.
func (e OutboxEvent) Failed() OutboxEvent {
	e.Attempts++
	return e
}

// RelayResult is one relay run: how many events went out, and whether the run stopped on a failure.
type RelayResult struct {
	Published int
	Failed    bool
}

var (
	// ErrOrderRefused: 422.
	ErrOrderRefused = errors.New("orders from this customer are refused")
	// ErrDuplicateEvent is returned for an event id that is already in the table of processed events.
	ErrDuplicateEvent = errors.New("the event was already processed")
)
