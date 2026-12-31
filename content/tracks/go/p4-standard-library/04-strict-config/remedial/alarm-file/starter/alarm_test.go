package alarm_test

import (
	"testing"

	"dojo/alarm"
)

func TestAClockIsTwoDigitsEach(t *testing.T) {
	got, err := alarm.Clock(7*60 + 5).MarshalText()
	if string(got) != "07:05" || err != nil {
		t.Errorf("MarshalText = %q, %v, want \"07:05\"", got, err)
	}
}
