package points_test

import (
	"errors"
	"slices"
	"strings"
	"testing"

	"dojo/points"
)

var (
	ada   = points.Member{ID: 1, Name: "Ada", Points: 50}
	alan  = points.Member{ID: 2, Name: "Alan", Points: 10}
	grace = points.Member{ID: 3, Name: "Grace", Points: 90}
)

func TestGetOfAnUnknownMember(t *testing.T) {
	db, _ := newFakeDB(t, ada)
	_, err := points.New(db).Get(t.Context(), 42)
	if !errors.Is(err, points.ErrNotFound) || !strings.Contains(err.Error(), "42") {
		t.Errorf("Get(42) = %v, want ErrNotFound that names the id", err)
	}
}

func TestRichestReadsEveryRow(t *testing.T) {
	db, _ := newFakeDB(t, ada, alan, grace)
	got, err := points.New(db).Richest(t.Context(), 50)
	if want := []points.Member{ada, grace}; err != nil || !slices.Equal(got, want) {
		t.Errorf("Richest(50) = %v, %v, want %v", got, err, want)
	}
}

func TestRichestReportsAReadThatStopsEarly(t *testing.T) {
	db, fake := newFakeDB(t, ada, alan, grace)
	fake.readErr = errors.New("connection reset")
	if _, err := points.New(db).Richest(t.Context(), 0); !errors.Is(err, fake.readErr) {
		t.Errorf("Richest = %v, want the read error: check rows.Err()", err)
	}
}

func TestMoveIsOneTransaction(t *testing.T) {
	db, fake := newFakeDB(t, ada, alan)
	if err := points.New(db).Move(t.Context(), 1, 2, 30); err != nil {
		t.Fatalf("Move = %v", err)
	}
	if got, want := fake.balances(), []int64{20, 40}; !slices.Equal(got, want) {
		t.Errorf("balances = %v, want %v", got, want)
	}
	if got, want := fake.events(), []string{"BEGIN", "UPDATE", "UPDATE", "COMMIT"}; !slices.Equal(got, want) {
		t.Errorf("statements = %v, want %v", got, want)
	}
}

func TestMoveToAnUnknownMemberChangesNothing(t *testing.T) {
	db, fake := newFakeDB(t, ada, alan)
	if err := points.New(db).Move(t.Context(), 1, 42, 30); !errors.Is(err, points.ErrNotFound) {
		t.Errorf("Move = %v, want ErrNotFound", err)
	}
	if got, want := fake.balances(), []int64{50, 10}; !slices.Equal(got, want) {
		t.Errorf("balances = %v, want %v: roll back", got, want)
	}
}

func TestMoveFromAnUnknownMember(t *testing.T) {
	db, fake := newFakeDB(t, ada)
	if err := points.New(db).Move(t.Context(), 42, 1, 30); !errors.Is(err, points.ErrNotFound) {
		t.Errorf("Move = %v, want ErrNotFound", err)
	}
	if got, want := fake.balances(), []int64{50}; !slices.Equal(got, want) {
		t.Errorf("balances = %v, want %v", got, want)
	}
}

func TestMoveWrapsTheDatabaseError(t *testing.T) {
	db, fake := newFakeDB(t, ada, alan)
	if err := points.New(db).Move(t.Context(), 1, 2, 51); !errors.Is(err, errNegative) {
		t.Errorf("Move = %v, want the database's error, wrapped", err)
	}
	if got := fake.events(); len(got) == 0 || got[len(got)-1] != "ROLLBACK" {
		t.Errorf("statements = %v, want a ROLLBACK at the end", got)
	}
}
