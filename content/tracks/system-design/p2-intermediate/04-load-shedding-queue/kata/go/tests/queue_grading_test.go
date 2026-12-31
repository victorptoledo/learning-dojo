package shedding_test

import (
	"slices"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	"dojo/shedding"
)

func queueOf(t *testing.T, capacity, limit int, maxWait time.Duration) (*shedding.Queue, *fakeClock) {
	t.Helper()
	clock := newFakeClock()
	queue, err := shedding.NewQueue(capacity, limit, maxWait, clock.now)
	if err != nil {
		t.Fatalf("NewQueue failed: %v", err)
	}
	return queue, clock
}

func offer(t *testing.T, queue *shedding.Queue, id string, priority shedding.Priority, want bool) {
	t.Helper()
	if got := queue.Offer(id, priority); got != want {
		t.Errorf("Offer(%q) = %v, want %v", id, got, want)
	}
}

func wantDrain(t *testing.T, queue *shedding.Queue, want ...string) {
	t.Helper()
	var got []string
	for id, ok := queue.Poll(); ok; id, ok = queue.Poll() {
		got = append(got, id)
	}
	if !slices.Equal(got, want) {
		t.Errorf("the queue served %v, want %v", got, want)
	}
}

func wantStats(t *testing.T, queue *shedding.Queue, want shedding.Stats) {
	t.Helper()
	if got := queue.Stats(); got != want {
		t.Errorf("Stats() = %+v, want %+v", got, want)
	}
}

func TestEachPriorityIsFirstInFirstOutAndCriticalGoesFirst(t *testing.T) {
	queue, _ := queueOf(t, 10, 10, time.Second)
	offer(t, queue, "s1", shedding.Sheddable, true)
	offer(t, queue, "c1", shedding.Critical, true)
	offer(t, queue, "s2", shedding.Sheddable, true)
	offer(t, queue, "c2", shedding.Critical, true)
	wantDrain(t, queue, "c1", "c2", "s1", "s2")
}

func TestSheddableWorkIsRefusedPastItsLimitButCriticalWorkIsNot(t *testing.T) {
	queue, _ := queueOf(t, 4, 2, time.Second)
	offer(t, queue, "s1", shedding.Sheddable, true)
	offer(t, queue, "s2", shedding.Sheddable, true)
	offer(t, queue, "s3", shedding.Sheddable, false)
	offer(t, queue, "c1", shedding.Critical, true)
	offer(t, queue, "c2", shedding.Critical, true)
	if queue.Len() != 4 {
		t.Errorf("Len() = %d, want 4", queue.Len())
	}
	offer(t, queue, "s4", shedding.Sheddable, false) // the limit counts jobs of any priority
	wantStats(t, queue, shedding.Stats{Accepted: 4, Rejected: 2})
}

func TestACriticalJobPushesOutTheNewestSheddableJob(t *testing.T) {
	queue, _ := queueOf(t, 3, 3, time.Second)
	for _, id := range []string{"s1", "s2", "s3"} {
		offer(t, queue, id, shedding.Sheddable, true)
	}
	offer(t, queue, "c1", shedding.Critical, true)
	wantStats(t, queue, shedding.Stats{Accepted: 4, Shed: 1})
	wantDrain(t, queue, "c1", "s1", "s2")
}

func TestAQueueFullOfCriticalWorkRejectsMore(t *testing.T) {
	queue, _ := queueOf(t, 2, 1, time.Second)
	offer(t, queue, "c1", shedding.Critical, true)
	offer(t, queue, "c2", shedding.Critical, true)
	offer(t, queue, "c3", shedding.Critical, false)
	wantStats(t, queue, shedding.Stats{Accepted: 2, Rejected: 1})
}

func TestJobsThatWaitedTooLongAreDroppedNotServed(t *testing.T) {
	queue, clock := queueOf(t, 10, 10, 2*time.Second)
	offer(t, queue, "old", shedding.Critical, true)
	clock.advance(1500 * time.Millisecond)
	offer(t, queue, "fresh", shedding.Critical, true)
	offer(t, queue, "fresh-s", shedding.Sheddable, true)
	clock.advance(500 * time.Millisecond) // old waited exactly 2 s and is expired
	wantDrain(t, queue, "fresh", "fresh-s")
	wantStats(t, queue, shedding.Stats{Accepted: 3, Expired: 1, Served: 2})
}

func TestExpiredJobsFreeRoomForNewWork(t *testing.T) {
	queue, clock := queueOf(t, 2, 2, time.Second)
	offer(t, queue, "a", shedding.Critical, true)
	offer(t, queue, "b", shedding.Sheddable, true)
	offer(t, queue, "c", shedding.Sheddable, false)
	clock.advance(time.Second)
	offer(t, queue, "c", shedding.Sheddable, true)
	if queue.Len() != 1 {
		t.Errorf("Len() = %d, want 1", queue.Len())
	}
	wantStats(t, queue, shedding.Stats{Accepted: 3, Rejected: 1, Expired: 2})
}

func TestAZeroSheddableLimitRefusesAllSheddableWork(t *testing.T) {
	queue, _ := queueOf(t, 5, 0, time.Second)
	offer(t, queue, "s", shedding.Sheddable, false)
	offer(t, queue, "c", shedding.Critical, true)
}

func TestConcurrentOffersNeverOverfillTheQueue(t *testing.T) {
	queue, _ := queueOf(t, 100, 50, time.Minute)
	var accepted atomic.Int32
	var producers sync.WaitGroup
	for range 1000 {
		producers.Go(func() {
			if queue.Offer("job", shedding.Critical) {
				accepted.Add(1)
			}
		})
	}
	producers.Wait()
	if accepted.Load() != 100 {
		t.Errorf("%d offers were accepted, want 100", accepted.Load())
	}
	wantStats(t, queue, shedding.Stats{Accepted: 100, Rejected: 900})
}

func TestImpossibleQueuesAreRefused(t *testing.T) {
	for _, tc := range []struct {
		capacity, limit int
		maxWait         time.Duration
	}{{0, 0, time.Second}, {5, 6, time.Second}, {5, -1, time.Second}, {5, 2, 0}} {
		if _, err := shedding.NewQueue(tc.capacity, tc.limit, tc.maxWait, time.Now); err == nil {
			t.Errorf("NewQueue(%d, %d, %v) should be refused", tc.capacity, tc.limit, tc.maxWait)
		}
	}
}
