package points_test

import (
	"testing"

	"dojo/points"
)

func TestGetReadsOneMember(t *testing.T) {
	db, _ := newFakeDB(t, points.Member{ID: 1, Name: "Ada", Points: 50})
	got, err := points.New(db).Get(t.Context(), 1)
	if want := (points.Member{ID: 1, Name: "Ada", Points: 50}); got != want || err != nil {
		t.Errorf("Get(1) = %+v, %v, want %+v", got, err, want)
	}
}
