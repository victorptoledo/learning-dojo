package shedding

import (
	"time"
)

// Queue is a bounded work queue that sheds low-priority work and drops jobs past their
// deadline. It is safe for concurrent use.
type Queue struct{}

// NewQueue returns an empty queue.
func NewQueue(capacity, sheddableLimit int, maxWait time.Duration, now func() time.Time) (*Queue, error) {
	panic("todo queue")
}

// Offer tells whether the job was queued.
func (q *Queue) Offer(id string, priority Priority) bool {
	panic("todo offer")
}

// Poll returns the next live job: critical first, oldest first.
func (q *Queue) Poll() (id string, ok bool) {
	panic("todo poll")
}

// Len counts the live jobs queued.
func (q *Queue) Len() int {
	panic("todo len")
}

// Stats returns the counters so far.
func (q *Queue) Stats() Stats {
	panic("todo stats")
}
