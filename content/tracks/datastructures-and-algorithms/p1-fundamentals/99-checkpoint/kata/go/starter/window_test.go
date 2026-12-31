package window_test

import (
	"testing"

	"dojo/window"
)

func newWindow(t *testing.T, windowMillis int64) *window.Window {
	t.Helper()
	w, err := window.New(windowMillis)
	if err != nil {
		t.Fatalf("New(%d) failed: %v", windowMillis, err)
	}
	return w
}

func record(t *testing.T, w *window.Window, timestamp int64, user string, latency int) {
	t.Helper()
	if err := w.Record(timestamp, user, latency); err != nil {
		t.Fatalf("Record(%d, %q, %d) failed: %v", timestamp, user, latency, err)
	}
}

func advance(t *testing.T, w *window.Window, now int64) {
	t.Helper()
	if err := w.AdvanceTo(now); err != nil {
		t.Fatalf("AdvanceTo(%d) failed: %v", now, err)
	}
}

func want(t *testing.T, w *window.Window, count, users, highest int) {
	t.Helper()
	if got, _ := w.MaxLatency(); w.Count() != count || w.DistinctUsers() != users || got != highest {
		t.Errorf("at %d: %d events, %d users, max latency %d; want %d, %d, %d",
			w.Now(), w.Count(), w.DistinctUsers(), got, count, users, highest)
	}
}

func TestTheExampleOfTheReadme(t *testing.T) {
	w := newWindow(t, 1_000)
	record(t, w, 100, "ada", 30)
	record(t, w, 400, "bob", 90)
	record(t, w, 900, "ada", 50)
	want(t, w, 3, 2, 90)
	advance(t, w, 1_400)
	want(t, w, 1, 1, 50)
}
