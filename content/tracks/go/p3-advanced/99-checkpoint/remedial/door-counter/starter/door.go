// Package door counts visitors who come in through many doors.
package door

import (
	"context"
	"errors"
	"time"
)

// ErrClosed is returned by Enter after Close.
var ErrClosed = errors.New("counter closed")

// Counter counts visitors in one goroutine.
type Counter struct {
	// todo: the channels and the total
}

// Start starts the goroutine that owns the count and reports it at intervals.
func Start(every time.Duration, report func(visitors int)) *Counter {
	panic("todo: write Start")
}

// Enter counts one visitor.
func (c *Counter) Enter(ctx context.Context) error {
	panic("todo: write Enter")
}

// Close reports what is left and stops the goroutine.
func (c *Counter) Close() {
	panic("todo: write Close")
}

// Total returns every visitor counted so far.
func (c *Counter) Total() int64 {
	panic("todo: write Total")
}
