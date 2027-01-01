package resilient

import (
	"context"
	"time"
)

// Sleep waits, or returns the error of the context if it is done before. Tests pass a function
// that records the waits instead.
func Sleep(ctx context.Context, d time.Duration) error {
	select {
	case <-ctx.Done():
		return ctx.Err()
	case <-time.After(d):
		return nil
	}
}
