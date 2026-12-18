package store_test

import (
	"context"
	"testing"

	"dojo/store"
)

func TestGetReadsAnOrder(t *testing.T) {
	db, f := newFakeDB(t)
	id := f.seed("ana", "paid", "gift")
	got, err := store.New(db).Get(context.Background(), id)
	if err != nil || got.Customer != "ana" || got.Note != "gift" {
		t.Errorf("Get(%d) = %+v, %v", id, got, err)
	}
}

func TestByStatusOneStatus(t *testing.T) {
	db, f := newFakeDB(t)
	f.seed("a", "new", "x")
	f.seed("b", "paid", "y")
	got, err := store.New(db).ByStatus(context.Background(), "paid")
	if err != nil || len(got) != 1 || got[0].Customer != "b" {
		t.Errorf("ByStatus(paid) = %+v, %v", got, err)
	}
}
