package calendar_test

import (
	"encoding/json"
	"testing"
	"time"

	"dojo/calendar"
)

func at(day, hour, minute int) time.Time {
	return time.Date(2026, 3, day, hour, minute, 0, 0, time.UTC)
}

func intervals(t *testing.T, got []calendar.Interval, want ...time.Time) {
	t.Helper()
	if len(got)*2 != len(want) {
		t.Fatalf("got %d intervals %v, want %d", len(got), got, len(want)/2)
	}
	for i, in := range got {
		if !in.Start.Equal(want[2*i]) || !in.End.Equal(want[2*i+1]) {
			t.Errorf("interval %d = [%v, %v), want [%v, %v)", i, in.Start, in.End, want[2*i], want[2*i+1])
		}
	}
}

const team = `BEGIN:VCALENDAR
BEGIN:VEVENT
UID:standup
DTSTART:20260302T090000Z
DURATION:PT15M
RRULE:FREQ=DAILY;COUNT=5
END:VEVENT
BEGIN:VEVENT
UID:review
DTSTART:20260303T091000Z
DTEND:20260303T100000Z
END:VEVENT
BEGIN:VEVENT
UID:lunch
DTSTART:20260303T100000Z
DTEND:20260303T110000Z
END:VEVENT
BEGIN:VEVENT
UID:late
DTSTART:20260303T170000Z
DTEND:20260303T190000Z
END:VEVENT
END:VCALENDAR
`

func TestBusyMergesOverlappingAndTouchingTime(t *testing.T) {
	events := parse(t, team)
	busy := calendar.Busy(events, at(3, 8, 0), at(3, 18, 0))
	intervals(t, busy,
		at(3, 9, 0), at(3, 11, 0), // stand-up, review and lunch touch
		at(3, 17, 0), at(3, 18, 0)) // clipped to the window
}

func TestBusyAcrossDaysAndFromSeveralCalendars(t *testing.T) {
	events := parse(t, team)
	events = append(events, parse(t, vevent("UID:other", "DTSTART:20260304T090500Z", "DURATION:PT30M"))...)
	busy := calendar.Busy(events, at(4, 0, 0), at(6, 0, 0))
	intervals(t, busy, at(4, 9, 0), at(4, 9, 35), at(5, 9, 0), at(5, 9, 15))
	if got := calendar.Busy(nil, at(4, 0, 0), at(5, 0, 0)); len(got) != 0 {
		t.Errorf("no events, got %v", got)
	}
}

func TestFreeIsTheGapsOfAtLeastTheMinimum(t *testing.T) {
	events := parse(t, team)
	busy := calendar.Busy(events, at(3, 8, 0), at(3, 18, 0))
	intervals(t, calendar.Free(busy, at(3, 8, 0), at(3, 18, 0), 30*time.Minute),
		at(3, 8, 0), at(3, 9, 0), at(3, 11, 0), at(3, 17, 0))
	intervals(t, calendar.Free(busy, at(3, 8, 0), at(3, 18, 0), 2*time.Hour),
		at(3, 11, 0), at(3, 17, 0))
	intervals(t, calendar.Free(nil, at(3, 8, 0), at(3, 9, 0), time.Hour), at(3, 8, 0), at(3, 9, 0))
	intervals(t, calendar.Free([]calendar.Interval{{at(3, 8, 0), at(3, 9, 0)}}, at(3, 8, 0), at(3, 9, 0), 0))
}

func TestIntervalsAreJSONInUTC(t *testing.T) {
	lisbon := zone(t, "Europe/Lisbon")
	in := calendar.Interval{Start: time.Date(2026, 7, 1, 9, 0, 0, 0, lisbon), End: time.Date(2026, 7, 1, 10, 0, 0, 0, lisbon)}
	data, err := json.Marshal(in)
	if err != nil {
		t.Fatal(err)
	}
	if string(data) != `{"start":"2026-07-01T08:00:00Z","end":"2026-07-01T09:00:00Z"}` {
		t.Errorf("got %s", data)
	}
}

func TestAReportOmitsEmptyFreeTime(t *testing.T) {
	report := calendar.Report{From: at(3, 8, 0), To: at(3, 9, 0), Busy: []calendar.Interval{{at(3, 8, 0), at(3, 9, 0)}}}
	data, err := json.Marshal(report)
	if err != nil {
		t.Fatal(err)
	}
	want := `{"from":"2026-03-03T08:00:00Z","to":"2026-03-03T09:00:00Z","busy":[{"start":"2026-03-03T08:00:00Z","end":"2026-03-03T09:00:00Z"}]}`
	if string(data) != want {
		t.Errorf("got  %s\nwant %s", data, want)
	}
}
