package alarm_test

import (
	"encoding/json"
	"errors"
	"strings"
	"testing"

	"dojo/alarm"
)

func load(t *testing.T, text string) alarm.Alarm {
	t.Helper()
	a, err := alarm.Load(strings.NewReader(text))
	if err != nil {
		t.Fatalf("Load(%s) = %v", text, err)
	}
	if a.Time == nil || a.Snooze == nil {
		t.Fatalf("Load(%s) = %+v, want a time and a snooze", text, a)
	}
	return a
}

func TestAClockReadsWhatItWrites(t *testing.T) {
	for text, want := range map[string]alarm.Clock{"00:00": 0, "07:30": 450, "23:59": 1439} {
		var c alarm.Clock
		if err := c.UnmarshalText([]byte(text)); err != nil || c != want {
			t.Errorf("UnmarshalText(%q) = %d, %v, want %d", text, c, err, want)
		}
		if back, _ := c.MarshalText(); string(back) != text {
			t.Errorf("MarshalText of %d = %q, want %q", c, back, text)
		}
	}
}

func TestABadClock(t *testing.T) {
	for _, text := range []string{"", "7:30", "24:00", "12:60", "0730", "07:30:00", " 7:30", "ab:cd"} {
		var c alarm.Clock
		if err := c.UnmarshalText([]byte(text)); !errors.Is(err, alarm.ErrBadClock) {
			t.Errorf("UnmarshalText(%q) = %v, want ErrBadClock", text, err)
		}
	}
}

func TestLoadAFullAlarm(t *testing.T) {
	a := load(t, `{"time": "07:30", "label": "Work", "snooze": 5}`+"\n")
	if *a.Time != 450 || a.Label != "Work" || *a.Snooze != 5 {
		t.Errorf("Load = %d, %q, %d", *a.Time, a.Label, *a.Snooze)
	}
}

func TestOnlyAMissingSnoozeGetsTheDefault(t *testing.T) {
	if a := load(t, `{"time": "07:30"}`); *a.Snooze != alarm.DefaultSnooze {
		t.Errorf("missing snooze = %d, want %d", *a.Snooze, alarm.DefaultSnooze)
	}
	if a := load(t, `{"time": "07:30", "snooze": 0}`); *a.Snooze != 0 {
		t.Errorf("explicit snooze = %d, want 0", *a.Snooze)
	}
}

func TestMidnightIsNotAMissingTime(t *testing.T) {
	if a := load(t, `{"time": "00:00"}`); *a.Time != 0 {
		t.Errorf("time = %d, want 0", *a.Time)
	}
	if _, err := alarm.Load(strings.NewReader(`{"label": "Work"}`)); !errors.Is(err, alarm.ErrNoTime) {
		t.Errorf("Load without a time = %v, want ErrNoTime", err)
	}
}

func TestLoadIsStrict(t *testing.T) {
	_, err := alarm.Load(strings.NewReader(`{"time": "07:30", "lable": "Work"}`))
	if err == nil || !strings.HasPrefix(err.Error(), "load alarm: ") || !strings.Contains(err.Error(), "lable") {
		t.Errorf("unknown field: %v", err)
	}
	for _, extra := range []string{`{"time": "08:00"}`, "x", "]"} {
		if _, err := alarm.Load(strings.NewReader(`{"time": "07:30"} ` + extra)); !errors.Is(err, alarm.ErrTrailingData) {
			t.Errorf("trailing %q: %v, want ErrTrailingData", extra, err)
		}
	}
}

func TestDecodingErrorsAreWrapped(t *testing.T) {
	if _, err := alarm.Load(strings.NewReader(`{"time": "7:30"}`)); !errors.Is(err, alarm.ErrBadClock) {
		t.Errorf("bad clock: %v, want ErrBadClock", err)
	}
	var syntax *json.SyntaxError
	if _, err := alarm.Load(strings.NewReader(`{"time" "07:30"}`)); !errors.As(err, &syntax) {
		t.Errorf("bad JSON: %v, want a *json.SyntaxError", err)
	}
}

func TestSaveLeavesOutWhatIsEmpty(t *testing.T) {
	at, zero := alarm.Clock(450), 0
	for want, a := range map[string]alarm.Alarm{
		`{"time":"07:30"}`:                           {Time: &at},
		`{"time":"07:30","label":"Work","snooze":0}`: {Time: &at, Label: "Work", Snooze: &zero},
	} {
		var out strings.Builder
		if err := alarm.Save(&out, a); err != nil {
			t.Fatal(err)
		}
		if out.String() != want+"\n" {
			t.Errorf("Save wrote %q, want %q", out.String(), want+"\n")
		}
	}
}
