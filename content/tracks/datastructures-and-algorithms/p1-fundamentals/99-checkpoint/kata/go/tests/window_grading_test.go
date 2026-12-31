package window_test

import (
	"fmt"
	"math/rand"
	"slices"
	"testing"
	"time"

	"dojo/window"
)

type event struct {
	timestamp int64
	user      string
	latency   int
}

// matches compares every answer with a scan of the live events.
func matches(t *testing.T, w *window.Window, live []event, now int64) {
	t.Helper()
	perUser := map[string]int{}
	highest, sum := 0, 0
	for _, e := range live {
		perUser[e.user]++
		highest = max(highest, e.latency)
		sum += e.latency
	}
	if w.Now() != now {
		t.Fatalf("Now() = %d, want %d", w.Now(), now)
	}
	want(t, w, len(live), len(perUser), highest)
	for _, user := range []string{"u0", "u1", "u2", "u3", "nobody"} {
		if w.CountFor(user) != perUser[user] {
			t.Errorf("at %d: CountFor(%q) = %d, want %d", now, user, w.CountFor(user), perUser[user])
		}
	}
	_, hasMax := w.MaxLatency()
	average, hasAverage := w.AverageLatency()
	if hasMax != (len(live) > 0) || hasAverage != hasMax {
		t.Errorf("at %d: ok is %v and %v for %d events", now, hasMax, hasAverage, len(live))
	}
	if hasAverage && average != float64(sum)/float64(len(live)) {
		t.Errorf("at %d: AverageLatency() = %v, want %v", now, average, float64(sum)/float64(len(live)))
	}
}

func TestRandomStreamsMatchASlowWindow(t *testing.T) {
	random := rand.New(rand.NewSource(21))
	for range 40 {
		size, now := 1+random.Int63n(50), int64(0)
		w := newWindow(t, size)
		var events []event
		for range 300 {
			now += random.Int63n(8)
			if random.Intn(5) == 0 {
				advance(t, w, now)
			} else {
				e := event{now, fmt.Sprint("u", random.Intn(4)), random.Intn(6)}
				events = append(events, e)
				record(t, w, e.timestamp, e.user, e.latency)
			}
			first := slices.IndexFunc(events, func(e event) bool { return e.timestamp > now-size })
			if first < 0 {
				first = len(events)
			}
			matches(t, w, events[first:], now)
		}
		if t.Failed() {
			return
		}
	}
}

func TestTheBoundaryIsExclusive(t *testing.T) {
	w := newWindow(t, 10)
	record(t, w, 5, "a", 1)
	advance(t, w, 14)
	want(t, w, 1, 1, 1) // 5 > 14 - 10
	advance(t, w, 15)
	matches(t, w, nil, 15) // 5 <= 15 - 10
}

func TestEqualLatenciesLeaveOneAtATime(t *testing.T) {
	w := newWindow(t, 3)
	record(t, w, 1, "a", 7)
	record(t, w, 2, "b", 7)
	record(t, w, 3, "c", 2)
	advance(t, w, 4)
	want(t, w, 2, 2, 7) // the second 7 is still there
	advance(t, w, 5)
	want(t, w, 1, 1, 2)
}

func TestBadInputIsRefused(t *testing.T) {
	if _, err := window.New(0); err == nil {
		t.Error("a window of 0 ms was accepted")
	}
	w := newWindow(t, 100)
	record(t, w, 50, "a", 1)
	for _, bad := range []event{{49, "a", 1}, {60, " ", 1}, {60, "", 1}, {60, "a", -1}} {
		if err := w.Record(bad.timestamp, bad.user, bad.latency); err == nil {
			t.Errorf("Record%v was accepted", bad)
		}
	}
	if err := w.AdvanceTo(10); err == nil {
		t.Error("the clock went back")
	}
	if w.Now() != 50 {
		t.Errorf("Now() = %d after refused calls, want 50", w.Now())
	}
	record(t, w, 50, "b", 3) // the same timestamp is fine
	want(t, w, 2, 2, 3)
}

func TestAMillionEventsWithALargeWindowAreFast(t *testing.T) {
	within(t, 5*time.Second, func() {
		w := newWindow(t, 200_000)
		users := make([]string, 5_000)
		for i := range users {
			users[i] = fmt.Sprint("user", i)
		}
		checksum := 0
		for i := 1; i <= 1_000_000; i++ {
			latency := i * 7_919 % 1_000
			if i%1_000 == 0 {
				latency = 5_000
			}
			record(t, w, int64(i), users[i%len(users)], latency)
			highest, _ := w.MaxLatency()
			average, _ := w.AverageLatency()
			checksum += w.Count() + w.DistinctUsers() + highest + int(average)
		}
		want(t, w, 200_000, 5_000, 5_000)
		if checksum <= 0 {
			t.Errorf("the answers sum to %d", checksum)
		}
	})
}
