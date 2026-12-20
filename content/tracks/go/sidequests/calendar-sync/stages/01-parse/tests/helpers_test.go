package calendar_test

import (
	"strings"
	"testing"
	"time"

	"dojo/calendar"
)

// zone loads a time zone or fails the test.
func zone(t *testing.T, name string) *time.Location {
	t.Helper()
	loc, err := time.LoadLocation(name)
	if err != nil {
		t.Fatal(err)
	}
	return loc
}

// parse reads a calendar written with "\n" line ends and fails the test on an error.
func parse(t *testing.T, text string) []calendar.Event {
	t.Helper()
	events, err := calendar.Parse(strings.NewReader(text))
	if err != nil {
		t.Fatalf("Parse: %v", err)
	}
	return events
}

// vevent wraps properties in a calendar with one event.
func vevent(props ...string) string {
	return "BEGIN:VCALENDAR\nBEGIN:VEVENT\n" + strings.Join(props, "\n") + "\nEND:VEVENT\nEND:VCALENDAR\n"
}
