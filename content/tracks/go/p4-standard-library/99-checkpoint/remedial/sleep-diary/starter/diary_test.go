package diary_test

import (
	"testing"
	"time"

	"dojo/diary"
)

func TestAnOrdinaryNight(t *testing.T) {
	got, err := diary.ParseNight("2026-01-10 23:30 -> 2026-01-11 07:00", time.UTC)
	if want := (diary.Night{Date: "2026-01-11", Minutes: 450}); got != want || err != nil {
		t.Errorf("ParseNight = %+v, %v, want %+v", got, err, want)
	}
}
