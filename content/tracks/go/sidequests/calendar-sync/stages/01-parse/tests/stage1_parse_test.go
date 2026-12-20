package calendar_test

import (
	"errors"
	"strconv"
	"strings"
	"testing"
	"time"

	"dojo/calendar"
)

func TestParseReadsEvents(t *testing.T) {
	lisbon := zone(t, "Europe/Lisbon")
	text := strings.Join([]string{
		"BEGIN:VCALENDAR",
		"VERSION:2.0",
		"BEGIN:VTIMEZONE",
		"TZID:Europe/Lisbon",
		"BEGIN:STANDARD",
		"DTSTART:19701025T020000",
		"END:STANDARD",
		"END:VTIMEZONE",
		"BEGIN:VEVENT",
		"UID:standup-1",
		`SUMMARY:Stand-up\, daily\; short\nteam\\ops`,
		"DTSTART;TZID=Europe/Lisbon:20260325T093000",
		"DTEND;TZID=Europe/Lisbon:20260325T094500",
		"BEGIN:VALARM",
		"TRIGGER:-PT5M",
		"DTSTART:not-a-date",
		"END:VALARM",
		"END:VEVENT",
		"BEGIN:VEVENT",
		"uid:review-2",
		"summary:Review",
		"dtstart:20260326T150000Z",
		"DURATION:PT1H30M",
		"X-UNKNOWN;FOO=bar:ignored",
		"END:VEVENT",
		"END:VCALENDAR",
	}, "\r\n") + "\r\n"
	events := parse(t, text)
	if len(events) != 2 {
		t.Fatalf("got %d events, want 2", len(events))
	}
	first := events[0]
	if first.UID != "standup-1" || first.Summary != "Stand-up, daily; short\nteam\\ops" {
		t.Errorf("first event = %q %q", first.UID, first.Summary)
	}
	wantStart := time.Date(2026, 3, 25, 9, 30, 0, 0, lisbon)
	if !first.Start.Equal(wantStart) || first.Start.Location().String() != "Europe/Lisbon" {
		t.Errorf("Start = %v, want %v in Europe/Lisbon", first.Start, wantStart)
	}
	if first.End.Sub(first.Start) != 15*time.Minute {
		t.Errorf("End = %v", first.End)
	}
	second := events[1]
	if second.UID != "review-2" || second.Summary != "Review" || second.Start.Location() != time.UTC {
		t.Errorf("second event = %+v", second)
	}
	if !second.End.Equal(time.Date(2026, 3, 26, 16, 30, 0, 0, time.UTC)) {
		t.Errorf("End = %v", second.End)
	}
}

func TestFoldedLinesAreJoined(t *testing.T) {
	events := parse(t, "BEGIN:VCALENDAR\nBEGIN:VEVENT\nUID:a\nSUMMARY:A long\n  title\n\twrapped\nDTSTART:20260101T100000Z\nDTE\n ND:20260101T110000Z\nEND:VEVENT\nEND:VCALENDAR\n")
	if events[0].Summary != "A long titlewrapped" {
		t.Errorf("Summary = %q", events[0].Summary)
	}
	if events[0].End.Hour() != 11 {
		t.Errorf("End = %v", events[0].End)
	}
}

func TestDurations(t *testing.T) {
	for value, want := range map[string]time.Duration{
		"PT45M": 45 * time.Minute, "P1D": 24 * time.Hour, "P1DT2H": 26 * time.Hour,
		"PT1H0M30S": time.Hour + 30*time.Second, "P2W": 14 * 24 * time.Hour,
	} {
		events := parse(t, vevent("UID:x", "DTSTART:20260101T000000Z", "DURATION:"+value))
		if got := events[0].End.Sub(events[0].Start); got != want {
			t.Errorf("DURATION:%s = %v, want %v", value, got, want)
		}
	}
}

func TestEmptyCalendar(t *testing.T) {
	if events := parse(t, "BEGIN:VCALENDAR\nEND:VCALENDAR\n"); len(events) != 0 {
		t.Errorf("got %v", events)
	}
	if events := parse(t, ""); len(events) != 0 {
		t.Errorf("got %v", events)
	}
}

func TestErrorsSayWhichLine(t *testing.T) {
	cases := []struct {
		text string
		line int
		has  string
	}{
		{vevent("UID:x", "DTSTART:20260101T100000", "DURATION:PT1H"), 4, "floating"},
		{vevent("UID:x", "DTSTART;TZID=Mars/Olympus:20260101T100000", "DURATION:PT1H"), 4, "time zone"},
		{vevent("UID:x", "DTSTART;TZID=Europe/Lisbon:20260101T100000Z", "DURATION:PT1H"), 4, "TZID"},
		{vevent("UID:x", "DTSTART:20260230T100000Z", "DURATION:PT1H"), 4, "date-time"},
		{vevent("UID:x", "DTSTART;VALUE=DATE:20260101", "DURATION:PT1H"), 4, "all-day"},
		{vevent("UID:x", "DTSTART:20260101T100000Z", "DURATION:1H"), 5, "duration"},
		{vevent("UID:x", "DTSTART:20260101T100000Z", "DURATION:PT"), 5, "duration"},
		{vevent("UID:x", "SUMMARY:bad \\q", "DTSTART:20260101T100000Z", "DURATION:PT1H"), 4, "escape"},
		{vevent("UID:x", "DTSTART:20260101T100000Z", "DURATION:PT1H", "DTEND:20260101T120000Z"), 2, "both"},
		{vevent("UID:x", "DTSTART:20260101T100000Z"), 2, "DTEND"},
		{vevent("DTSTART:20260101T100000Z", "DURATION:PT1H"), 2, "UID"},
		{vevent("UID:x", "DURATION:PT1H"), 2, "DTSTART"},
		{vevent("UID:x", "DTSTART:20260101T100000Z", "DTEND:20260101T100000Z"), 2, "before"},
		{vevent("UID:x", "SUMMARY no colon"), 4, "colon"},
		{" starts folded\n", 1, "continuation"},
		{"BEGIN:VCALENDAR\nBEGIN:VEVENT\nUID:x\n", 2, "never closed"},
		{"BEGIN:VCALENDAR\nEND:VEVENT\n", 2, "close"},
	}
	for _, c := range cases {
		_, err := calendar.Parse(strings.NewReader(c.text))
		var perr *calendar.ParseError
		if !errors.As(err, &perr) {
			t.Errorf("%q: error %v is not a *ParseError", c.text, err)
			continue
		}
		if perr.Line != c.line || !strings.Contains(perr.Msg, c.has) {
			t.Errorf("%q: got line %d %q, want line %d with %q", c.text, perr.Line, perr.Msg, c.line, c.has)
		}
		if perr.Error() != "line "+strconv.Itoa(perr.Line)+": "+perr.Msg {
			t.Errorf("Error() = %q", perr.Error())
		}
	}
}
