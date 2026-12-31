package window

import (
	"errors"
	"fmt"
	"strings"
)

type event struct {
	timestamp int64
	user      string
	latency   int
}

// Window answers questions about the events of the last windowMillis milliseconds in O(1).
type Window struct {
	windowMillis int64
	now          int64
	events       []event
	maxima       []event // decreasing latencies: the first is the maximum
	perUser      map[string]int
	latencySum   int
}

// New returns an empty window with its clock at 0.
func New(windowMillis int64) (*Window, error) {
	if windowMillis < 1 {
		return nil, errors.New("the window must be at least 1 ms")
	}
	return &Window{windowMillis: windowMillis, perUser: map[string]int{}}, nil
}

// Record moves the clock to the timestamp and adds an event.
func (w *Window) Record(timestamp int64, user string, latencyMs int) error {
	if strings.TrimSpace(user) == "" {
		return errors.New("a user is required")
	}
	if latencyMs < 0 {
		return errors.New("a latency cannot be negative")
	}
	if err := w.AdvanceTo(timestamp); err != nil {
		return err
	}
	added := event{timestamp, user, latencyMs}
	w.events = append(w.events, added)
	w.perUser[user]++
	w.latencySum += latencyMs
	for len(w.maxima) > 0 && w.maxima[len(w.maxima)-1].latency < latencyMs {
		w.maxima = w.maxima[:len(w.maxima)-1] // smaller and older: never the maximum again
	}
	w.maxima = append(w.maxima, added)
	return nil
}

// AdvanceTo moves the clock forward and drops the events that left the window.
func (w *Window) AdvanceTo(now int64) error {
	if now < w.now {
		return fmt.Errorf("time cannot go back from %d to %d", w.now, now)
	}
	w.now = now
	oldest := now - w.windowMillis
	for len(w.events) > 0 && w.events[0].timestamp <= oldest {
		gone := w.events[0]
		w.events = w.events[1:]
		w.latencySum -= gone.latency
		w.perUser[gone.user]--
		if w.perUser[gone.user] == 0 {
			delete(w.perUser, gone.user)
		}
	}
	for len(w.maxima) > 0 && w.maxima[0].timestamp <= oldest {
		w.maxima = w.maxima[1:]
	}
	return nil
}

// Now is the clock.
func (w *Window) Now() int64 {
	return w.now
}

// Count is the number of events in the window.
func (w *Window) Count() int {
	return len(w.events)
}

// DistinctUsers is the number of users with at least one event in the window.
func (w *Window) DistinctUsers() int {
	return len(w.perUser)
}

// CountFor is the number of the user's events in the window.
func (w *Window) CountFor(user string) int {
	return w.perUser[user]
}

// MaxLatency is the largest latency in the window; ok is false when the window is empty.
func (w *Window) MaxLatency() (latency int, ok bool) {
	if len(w.maxima) == 0 {
		return 0, false
	}
	return w.maxima[0].latency, true
}

// AverageLatency is the mean latency in the window; ok is false when the window is empty.
func (w *Window) AverageLatency() (latency float64, ok bool) {
	if len(w.events) == 0 {
		return 0, false
	}
	return float64(w.latencySum) / float64(len(w.events)), true
}
