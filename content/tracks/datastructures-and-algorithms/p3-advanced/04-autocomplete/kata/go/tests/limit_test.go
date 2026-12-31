package autocomplete_test

import (
	"testing"
	"time"
)

// within fails the test, without waiting for the end, when the work takes longer than this.
func within(t *testing.T, limit time.Duration, work func()) {
	t.Helper()
	done := make(chan struct{})
	go func() {
		defer close(done)
		work()
	}()
	select {
	case <-done:
	case <-time.After(limit):
		t.Fatalf("still running after %v: is this algorithm fast enough?", limit)
	}
}
