package storeroom_test

import (
	"testing"

	"dojo/storeroom"
)

func TestPutThenTake(t *testing.T) {
	var room storeroom.Room
	if err := room.Put("rope", 3); err != nil {
		t.Fatalf("Put = %v", err)
	}
	if err := room.Take("rope", 1); err != nil {
		t.Fatalf("Take = %v", err)
	}
	if got := room.Count("rope"); got != 2 {
		t.Errorf("Count = %d, want 2", got)
	}
}
