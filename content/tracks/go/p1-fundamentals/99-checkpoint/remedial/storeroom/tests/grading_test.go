package storeroom_test

import (
	"errors"
	"strings"
	"testing"

	"dojo/storeroom"
)

func roomWith(t *testing.T, item string, count int) *storeroom.Room {
	t.Helper()
	room := &storeroom.Room{}
	if err := room.Put(item, count); err != nil {
		t.Fatalf("Put(%q, %d) = %v", item, count, err)
	}
	return room
}

func TestAnEmptyRoomWorks(t *testing.T) {
	var room storeroom.Room
	if got := room.Count("rope"); got != 0 {
		t.Errorf("Count = %d, want 0", got)
	}
	if err := room.Take("rope", 1); !errors.Is(err, storeroom.ErrUnknownItem) {
		t.Errorf("Take = %v, want ErrUnknownItem", err)
	}
}

func TestPutAddsUp(t *testing.T) {
	room := roomWith(t, "rope", 2)
	if err := room.Put("rope", 3); err != nil {
		t.Fatal(err)
	}
	if got := room.Count("rope"); got != 5 {
		t.Errorf("Count = %d, want 5", got)
	}
}

func TestBadCounts(t *testing.T) {
	room := roomWith(t, "rope", 2)
	for _, count := range []int{0, -1} {
		if err := room.Put("rope", count); !errors.Is(err, storeroom.ErrBadCount) {
			t.Errorf("Put(rope, %d) = %v, want ErrBadCount", count, err)
		}
		if err := room.Take("rope", count); !errors.Is(err, storeroom.ErrBadCount) {
			t.Errorf("Take(rope, %d) = %v, want ErrBadCount", count, err)
		}
	}
	if got := room.Count("rope"); got != 2 {
		t.Errorf("Count = %d, want 2: a bad count changes nothing", got)
	}
}

func TestAnUnknownItemIsNamed(t *testing.T) {
	err := roomWith(t, "rope", 1).Take("kite", 1)
	if !errors.Is(err, storeroom.ErrUnknownItem) || !strings.Contains(err.Error(), "kite") {
		t.Errorf("Take(kite) = %v, want ErrUnknownItem that names the item", err)
	}
}

func TestAShortageIsATypedError(t *testing.T) {
	room := roomWith(t, "rope", 2)
	err := room.Take("rope", 5)
	var shortage *storeroom.ShortageError
	if !errors.As(err, &shortage) {
		t.Fatalf("Take(rope, 5) = %v, want a *ShortageError", err)
	}
	if *shortage != (storeroom.ShortageError{Item: "rope", Want: 5, Have: 2}) {
		t.Errorf("shortage = %+v", *shortage)
	}
	if got, want := shortage.Error(), "rope: want 5, have 2"; got != want {
		t.Errorf("Error() = %q, want %q", got, want)
	}
	if got := room.Count("rope"); got != 2 {
		t.Errorf("Count = %d, want 2: a failed Take changes nothing", got)
	}
}

func TestAnItemAtZeroIsStillKnown(t *testing.T) {
	room := roomWith(t, "rope", 1)
	if err := room.Take("rope", 1); err != nil {
		t.Fatal(err)
	}
	var shortage *storeroom.ShortageError
	if err := room.Take("rope", 1); !errors.As(err, &shortage) {
		t.Errorf("Take = %v, want a *ShortageError", err)
	}
}

func TestTakeAllGoesOnAfterAFailure(t *testing.T) {
	room := roomWith(t, "rope", 1)
	if err := room.Put("tent", 1); err != nil {
		t.Fatal(err)
	}
	err := room.TakeAll("kite", "rope", "rope", "tent")
	var shortage *storeroom.ShortageError
	if !errors.Is(err, storeroom.ErrUnknownItem) || !errors.As(err, &shortage) {
		t.Errorf("TakeAll = %v, want both failures", err)
	}
	if room.Count("rope") != 0 || room.Count("tent") != 0 {
		t.Errorf("rope %d, tent %d: want both taken", room.Count("rope"), room.Count("tent"))
	}
}

func TestTakeAllWithoutFailuresIsNil(t *testing.T) {
	if err := roomWith(t, "rope", 1).TakeAll("rope"); err != nil {
		t.Errorf("TakeAll = %v, want nil", err)
	}
	if err := roomWith(t, "rope", 1).TakeAll(); err != nil {
		t.Errorf("TakeAll() = %v, want nil", err)
	}
}
