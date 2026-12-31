package kitchen_test

import (
	"slices"
	"strconv"
	"sync/atomic"
	"testing"
	"testing/synctest"
	"time"

	"dojo/kitchen"
)

func TestDishesKeepTheOrderOfTheOrders(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		got := kitchen.Cook([]string{"30", "20", "10"}, 3, func(order string) string {
			ms, _ := strconv.Atoi(order)
			time.Sleep(time.Duration(ms) * time.Millisecond)
			return "dish " + order
		})
		if want := []string{"dish 30", "dish 20", "dish 10"}; !slices.Equal(got, want) {
			t.Errorf("Cook = %v, want %v", got, want)
		}
	})
}

func TestTheCooksWorkAtTheSameTimeButNoMoreThanThey(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		var active, tooMany atomic.Int64
		start := time.Now()
		kitchen.Cook(make([]string, 10), 4, func(string) string {
			if active.Add(1) > 4 {
				tooMany.Add(1)
			}
			defer active.Add(-1)
			time.Sleep(10 * time.Millisecond)
			return ""
		})
		if tooMany.Load() > 0 {
			t.Error("more than 4 calls ran at once")
		}
		if got, want := time.Since(start), 30*time.Millisecond; got != want {
			t.Errorf("10 orders of 10ms with 4 cooks took %v, want %v", got, want)
		}
	})
}

func TestFewerThanOneCookMeansOne(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		start := time.Now()
		kitchen.Cook(make([]string, 3), 0, func(string) string {
			time.Sleep(10 * time.Millisecond)
			return ""
		})
		if got, want := time.Since(start), 30*time.Millisecond; got != want {
			t.Errorf("3 orders with 0 cooks took %v, want %v", got, want)
		}
	})
}

func TestNoOrders(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		if got := kitchen.Cook(nil, 3, func(s string) string { return s }); len(got) != 0 {
			t.Errorf("Cook(nil) = %v, want none", got)
		}
	})
}

// send returns a channel that gives the values, one every pause, and is then closed.
func send(pause time.Duration, values ...int) <-chan int {
	out := make(chan int)
	go func() {
		defer close(out)
		for _, v := range values {
			time.Sleep(pause)
			out <- v
		}
	}()
	return out
}

func TestMergeReceivesEverythingAndCloses(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		var got []int
		for v := range kitchen.Merge(send(time.Second, 1, 2, 3), send(time.Minute, 10, 20), send(0)) {
			got = append(got, v)
		}
		if want := []int{1, 2, 3, 10, 20}; !slices.Equal(got, want) {
			t.Errorf("Merge gave %v, want %v", got, want)
		}
	})
}

func TestMergeDoesNotWaitForASlowSource(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		start := time.Now()
		merged := kitchen.Merge(send(time.Hour, 1), send(time.Second, 2))
		if got := <-merged; got != 2 {
			t.Errorf("first value = %d, want 2", got)
		}
		if got := time.Since(start); got != time.Second {
			t.Errorf("the first value came after %v, want 1s", got)
		}
		for range merged {
		}
	})
}

func TestMergeOfNothingIsClosed(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		if _, open := <-kitchen.Merge[int](); open {
			t.Error("Merge() gave a value, want a closed channel")
		}
	})
}
