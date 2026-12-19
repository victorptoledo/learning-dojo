package calendar_test

import (
	"errors"
	"strings"
	"testing"
	"time"

	"dojo/calendar"
)

func starts(occurrences []calendar.Occurrence) []string {
	var out []string
	for _, o := range occurrences {
		out = append(out, o.Start.Format("2006-01-02 15:04 MST"))
	}
	return out
}

func equal(t *testing.T, got, want []string) {
	t.Helper()
	if strings.Join(got, " | ") != strings.Join(want, " | ") {
		t.Errorf("got  %v\nwant %v", got, want)
	}
}

func TestASingleEventOccursOnceIfItOverlaps(t *testing.T) {
	ev := parse(t, vevent("UID:x", "DTSTART:20260101T100000Z", "DTEND:20260101T110000Z"))[0]
	if ev.Rule != nil {
		t.Fatal("Rule should be nil")
	}
	day := time.Date(2026, 1, 1, 0, 0, 0, 0, time.UTC)
	equal(t, starts(ev.Occurrences(day, day.Add(24*time.Hour))), []string{"2026-01-01 10:00 UTC"})
	equal(t, starts(ev.Occurrences(day.Add(10*time.Hour+30*time.Minute), day.Add(12*time.Hour))), []string{"2026-01-01 10:00 UTC"})
	equal(t, starts(ev.Occurrences(day.Add(11*time.Hour), day.Add(12*time.Hour))), nil)
	equal(t, starts(ev.Occurrences(day, day.Add(10*time.Hour))), nil)
}

func TestDailyKeepsTheWallClockAcrossDaylightSaving(t *testing.T) {
	ev := parse(t, vevent("UID:x", "DTSTART;TZID=Europe/Lisbon:20260327T093000",
		"DURATION:PT30M", "RRULE:FREQ=DAILY;COUNT=4"))[0]
	from := time.Date(2026, 1, 1, 0, 0, 0, 0, time.UTC)
	got := ev.Occurrences(from, from.AddDate(1, 0, 0))
	equal(t, starts(got), []string{"2026-03-27 09:30 WET", "2026-03-28 09:30 WET",
		"2026-03-29 09:30 WEST", "2026-03-30 09:30 WEST"})
	if got[2].End.Sub(got[2].Start) != 30*time.Minute {
		t.Errorf("each occurrence lasts as long as the event")
	}
	if !got[2].Start.Equal(time.Date(2026, 3, 29, 8, 30, 0, 0, time.UTC)) {
		t.Errorf("after the change 09:30 is 08:30 UTC, got %v", got[2].Start.UTC())
	}
}

func TestWeeklyOnSeveralDaysWithIntervalAndUntil(t *testing.T) {
	// Wednesday 7 January 2026; every other week on Monday and Wednesday.
	ev := parse(t, vevent("UID:x", "DTSTART;TZID=America/Sao_Paulo:20260107T180000",
		"DURATION:PT1H", "RRULE:FREQ=WEEKLY;INTERVAL=2;BYDAY=MO,WE;UNTIL=20260204T210000Z"))[0]
	from := time.Date(2026, 1, 1, 0, 0, 0, 0, time.UTC)
	equal(t, starts(ev.Occurrences(from, from.AddDate(0, 3, 0))), []string{
		"2026-01-07 18:00 -03", "2026-01-19 18:00 -03", "2026-01-21 18:00 -03",
		"2026-02-02 18:00 -03", "2026-02-04 18:00 -03"})
}

func TestWeeklyWithoutBydayUsesTheStartDay(t *testing.T) {
	ev := parse(t, vevent("UID:x", "DTSTART:20260105T080000Z", "DURATION:PT1H", "RRULE:FREQ=WEEKLY"))[0]
	from := time.Date(2026, 1, 20, 0, 0, 0, 0, time.UTC)
	equal(t, starts(ev.Occurrences(from, from.AddDate(0, 0, 14))), []string{
		"2026-01-26 08:00 UTC", "2026-02-02 08:00 UTC"})
}

func TestExdateRemovesOccurrencesAfterCount(t *testing.T) {
	ev := parse(t, vevent("UID:x", "DTSTART:20260105T080000Z", "DURATION:PT1H",
		"RRULE:FREQ=DAILY;INTERVAL=3;COUNT=4", "EXDATE:20260108T080000Z,20260111T080000Z"))[0]
	from := time.Date(2026, 1, 1, 0, 0, 0, 0, time.UTC)
	equal(t, starts(ev.Occurrences(from, from.AddDate(0, 1, 0))), []string{
		"2026-01-05 08:00 UTC", "2026-01-14 08:00 UTC"})
}

func TestAnEndlessRuleStopsAtTheWindow(t *testing.T) {
	ev := parse(t, vevent("UID:x", "DTSTART:20200101T120000Z", "DURATION:PT1H", "RRULE:FREQ=DAILY"))[0]
	from := time.Date(2026, 6, 1, 12, 30, 0, 0, time.UTC)
	got := ev.Occurrences(from, from.Add(48*time.Hour))
	equal(t, starts(got), []string{"2026-06-01 12:00 UTC", "2026-06-02 12:00 UTC", "2026-06-03 12:00 UTC"})
}

func TestBadRulesAreParseErrors(t *testing.T) {
	for _, rule := range []string{
		"RRULE:FREQ=MONTHLY", "RRULE:COUNT=3", "RRULE:FREQ=DAILY;COUNT=0",
		"RRULE:FREQ=DAILY;COUNT=2;UNTIL=20260101T000000Z", "RRULE:FREQ=DAILY;BYDAY=MO",
		"RRULE:FREQ=WEEKLY;BYDAY=XX", "RRULE:FREQ=WEEKLY;BYDAY=MO,MO", "RRULE:FREQ=DAILY;UNTIL=20260101T000000",
		"RRULE:FREQ=DAILY;BYMONTH=1", "RRULE:FREQ=DAILY;FREQ=DAILY", "EXDATE:20260101T000000",
	} {
		_, err := calendar.Parse(strings.NewReader(vevent("UID:x", "DTSTART:20260105T080000Z", "DURATION:PT1H", rule)))
		var perr *calendar.ParseError
		if !errors.As(err, &perr) || perr.Line != 6 {
			t.Errorf("%s: got %v, want a ParseError on line 6", rule, err)
		}
	}
}
