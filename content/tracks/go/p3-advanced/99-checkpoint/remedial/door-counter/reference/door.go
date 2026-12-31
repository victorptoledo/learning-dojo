// Package door counts visitors who come in through many doors.
package door

import (
	"context"
	"errors"
	"sync"
	"sync/atomic"
	"time"
)

// ErrClosed is returned by Enter after Close.
var ErrClosed = errors.New("counter closed")

// Counter counts visitors in one goroutine.
type Counter struct {
	visitors chan struct{} // unbuffered and never closed: Enter may still be sending
	stop     chan struct{} // closed by Close
	done     chan struct{} // closed when the owner goroutine returns
	once     sync.Once
	total    atomic.Int64
}

// Start starts the goroutine that owns the count and reports it at intervals.
func Start(every time.Duration, report func(visitors int)) *Counter {
	c := &Counter{
		visitors: make(chan struct{}),
		stop:     make(chan struct{}),
		done:     make(chan struct{}),
	}
	go c.run(every, report)
	return c
}

func (c *Counter) run(every time.Duration, report func(int)) {
	defer close(c.done)
	ticker := time.NewTicker(every)
	defer ticker.Stop()
	count := 0
	flush := func() {
		if count > 0 {
			report(count)
			count = 0
		}
	}
	for {
		select {
		case <-c.visitors:
			count++
			c.total.Add(1)
		case <-ticker.C:
			flush()
		case <-c.stop:
			flush()
			return
		}
	}
}

// Enter counts one visitor.
func (c *Counter) Enter(ctx context.Context) error {
	// select picks at random when several cases are ready, so look at these first.
	select {
	case <-c.stop:
		return ErrClosed
	default:
	}
	if err := ctx.Err(); err != nil {
		return err
	}
	select {
	case c.visitors <- struct{}{}:
		return nil
	case <-c.stop:
		return ErrClosed
	case <-ctx.Done():
		return ctx.Err()
	}
}

// Close reports what is left and stops the goroutine.
func (c *Counter) Close() {
	c.once.Do(func() { close(c.stop) })
	<-c.done
}

// Total returns every visitor counted so far.
func (c *Counter) Total() int64 {
	return c.total.Load()
}
