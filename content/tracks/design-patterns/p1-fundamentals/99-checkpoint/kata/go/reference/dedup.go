package notify

import (
	"fmt"
	"time"
)

// DeduplicatingChannel is a decorator: it drops a message equal to one delivered less than
// window ago. Only successful deliveries count, so a failed send can be retried at once.
type DeduplicatingChannel struct {
	inner         Channel
	clock         func() time.Time
	window        time.Duration
	lastDelivered map[Message]time.Time
}

// NewDeduplicatingChannel wraps inner; window must be positive.
func NewDeduplicatingChannel(inner Channel, clock func() time.Time, window time.Duration) (*DeduplicatingChannel, error) {
	if window <= 0 {
		return nil, fmt.Errorf("window must be positive, got %v", window)
	}
	return &DeduplicatingChannel{inner: inner, clock: clock, window: window, lastDelivered: map[Message]time.Time{}}, nil
}

// Deliver drops a recent duplicate and remembers what the inner channel delivered.
func (c *DeduplicatingChannel) Deliver(message Message) error {
	now := c.clock()
	if last, ok := c.lastDelivered[message]; ok && now.Sub(last) < c.window {
		return nil
	}
	if err := c.inner.Deliver(message); err != nil {
		return err
	}
	c.lastDelivered[message] = now
	return nil
}
