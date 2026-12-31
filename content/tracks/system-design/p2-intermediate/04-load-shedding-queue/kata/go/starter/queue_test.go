package shedding_test

import (
	"testing"
	"time"

	"dojo/shedding"
)

func TestCriticalJobsAreServedBeforeSheddableOnes(t *testing.T) {
	queue, err := shedding.NewQueue(10, 8, 5*time.Second, newFakeClock().now)
	if err != nil {
		t.Fatal(err)
	}
	queue.Offer("prefetch", shedding.Sheddable)
	queue.Offer("checkout", shedding.Critical)
	for _, want := range []string{"checkout", "prefetch"} {
		if got, ok := queue.Poll(); !ok || got != want {
			t.Errorf("Poll() = %q, %v; want %q", got, ok, want)
		}
	}
}
