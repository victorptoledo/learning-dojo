package door_test

import (
	"context"
	"errors"
	"slices"
	"sync"
	"sync/atomic"
	"testing"
	"testing/synctest"
	"time"

	"dojo/door"
)

func enter(t *testing.T, c *door.Counter, visitors int) {
	t.Helper()
	for range visitors {
		if err := c.Enter(t.Context()); err != nil {
			t.Fatalf("Enter = %v", err)
		}
	}
}

func TestItReportsAtEachInterval(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		var reports []int
		c := door.Start(time.Minute, func(n int) { reports = append(reports, n) })
		enter(t, c, 2)
		time.Sleep(90 * time.Second) // one report, at 1m
		enter(t, c, 5)
		time.Sleep(time.Minute) // another one, at 2m
		c.Close()
		if want := []int{2, 5}; !slices.Equal(reports, want) {
			t.Errorf("reports = %v, want %v", reports, want)
		}
	})
}

func TestAQuietIntervalHasNoReport(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		var reports []int
		c := door.Start(time.Minute, func(n int) { reports = append(reports, n) })
		time.Sleep(10 * time.Minute)
		c.Close()
		if len(reports) != 0 {
			t.Errorf("reports = %v, want none", reports)
		}
	})
}

func TestEnterAfterClose(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		c := door.Start(time.Minute, func(int) {})
		c.Close()
		for range 50 {
			if err := c.Enter(t.Context()); !errors.Is(err, door.ErrClosed) {
				t.Fatalf("Enter = %v, want ErrClosed", err)
			}
		}
	})
}

func TestEnterGivesUpWithItsContext(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		// The report takes an hour, and meanwhile the owner cannot count anybody.
		c := door.Start(time.Minute, func(int) { time.Sleep(time.Hour) })
		enter(t, c, 1)
		time.Sleep(61 * time.Second)
		ctx, cancel := context.WithTimeout(t.Context(), time.Second)
		defer cancel()
		if err := c.Enter(ctx); !errors.Is(err, context.DeadlineExceeded) {
			t.Errorf("Enter = %v, want DeadlineExceeded", err)
		}
		c.Close()
		if got := c.Total(); got != 1 {
			t.Errorf("Total = %d, want 1: the second visitor gave up", got)
		}
	})
}

func TestCloseIsSafeToRepeat(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		var reports atomic.Int64
		c := door.Start(time.Minute, func(int) { reports.Add(1) })
		enter(t, c, 1)
		var wg sync.WaitGroup
		for range 5 {
			wg.Go(func() {
				c.Close()
				if reports.Load() != 1 {
					t.Error("Close returned before the last report")
				}
			})
		}
		wg.Wait()
		c.Close()
	})
}

func TestNoVisitorIsLostWhileClosing(t *testing.T) {
	reported := 0
	c := door.Start(time.Microsecond, func(n int) { reported += n })
	var counted atomic.Int64
	var wg sync.WaitGroup
	for range 8 {
		wg.Go(func() {
			for c.Enter(context.Background()) == nil {
				counted.Add(1)
			}
		})
	}
	time.Sleep(20 * time.Millisecond)
	c.Close()
	wg.Wait()
	if int64(reported) != counted.Load() || c.Total() != counted.Load() {
		t.Errorf("%d entered, %d reported, Total = %d: want the same number",
			counted.Load(), reported, c.Total())
	}
}
