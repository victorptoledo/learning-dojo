package store_test

import (
	"context"
	"errors"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/store"
)

func ids(orders []store.Order) []int64 {
	out := []int64{}
	for _, o := range orders {
		out = append(out, o.ID)
	}
	return out
}

func TestGetReadsNullableColumns(t *testing.T) {
	db, f := newFakeDB(t)
	plain := f.seed("ana", "paid", nil)
	gift := f.seed("bruno", "new", "gift wrap")
	s := store.New(db)
	got, err := s.Get(context.Background(), plain)
	if err != nil {
		t.Fatalf("Get(%d) = %v (a NULL note needs sql.NullString)", plain, err)
	}
	if got != (store.Order{ID: plain, Customer: "ana", Status: "paid", Note: ""}) {
		t.Errorf("Get(%d) = %+v", plain, got)
	}
	got, err = s.Get(context.Background(), gift)
	if err != nil || got.Note != "gift wrap" || got.Customer != "bruno" {
		t.Errorf("Get(%d) = %+v, %v", gift, got, err)
	}
}

func TestGetMissingWrapsErrNotFound(t *testing.T) {
	db, _ := newFakeDB(t)
	_, err := store.New(db).Get(context.Background(), 42)
	if !errors.Is(err, store.ErrNotFound) {
		t.Fatalf("Get(42) error = %v, want one wrapping store.ErrNotFound", err)
	}
	if !strings.Contains(err.Error(), "42") {
		t.Errorf("error %q should name the id", err)
	}
}

func TestByStatusUsesOnePlaceholderPerStatus(t *testing.T) {
	db, f := newFakeDB(t)
	f.seed("a", "new", nil)
	f.seed("b", "paid", nil)
	f.seed("c", "shipped", "fragile")
	f.seed("d", "paid", nil)
	s := store.New(db)
	got, err := s.ByStatus(context.Background(), "paid", "shipped")
	if err != nil {
		t.Fatalf("ByStatus = %v", err)
	}
	if !slices.Equal(ids(got), []int64{2, 3, 4}) || got[1].Note != "fragile" {
		t.Errorf("ByStatus(paid, shipped) = %+v", got)
	}
	wanted := []string{"new", "paid", "shipped", "cancelled"}
	got, err = s.ByStatus(context.Background(), wanted...)
	if err != nil || len(got) != 4 {
		t.Errorf("ByStatus(4 statuses...) = %d orders, %v; want 4", len(got), err)
	}
	got, err = s.ByStatus(context.Background(), "cancelled")
	if err != nil || len(got) != 0 {
		t.Errorf("ByStatus(cancelled) = %+v, %v; want no orders", got, err)
	}
}

func TestByStatusWithoutStatusesSkipsTheDatabase(t *testing.T) {
	db, f := newFakeDB(t)
	f.seed("a", "new", nil)
	got, err := store.New(db).ByStatus(context.Background())
	if err != nil || len(got) != 0 {
		t.Errorf("ByStatus() = %+v, %v; want nothing", got, err)
	}
	if n := f.queryCount(); n != 0 {
		t.Errorf("ByStatus() ran %d statements, want 0", n)
	}
}

func TestPlaceCommitsTheOrderAndItsItems(t *testing.T) {
	db, f := newFakeDB(t)
	f.seed("old", "paid", nil)
	id, err := store.New(db).Place(context.Background(), "carla", "", store.Item{SKU: "pen", Qty: 2}, store.Item{SKU: "ink", Qty: 1})
	if err != nil {
		t.Fatalf("Place = %v", err)
	}
	if id != 2 {
		t.Errorf("Place returned id %d, want 2 (from RETURNING id)", id)
	}
	o, ok := f.order(id)
	if !ok || o.customer != "carla" || o.status != "new" || o.note != nil {
		t.Errorf("stored order = %+v (an empty note must be stored as NULL)", o)
	}
	items := f.itemsOf(id)
	if len(items) != 2 || items[0].sku != "pen" || items[0].qty != 2 || items[1].sku != "ink" {
		t.Errorf("stored items = %+v", items)
	}
	want := []string{"BEGIN", "INSERT orders", "INSERT order_items", "INSERT order_items", "COMMIT"}
	if got := f.events(); !slices.Equal(got, want) {
		t.Errorf("statements = %v, want %v", got, want)
	}
}

func TestPlaceKeepsANote(t *testing.T) {
	db, f := newFakeDB(t)
	id, err := store.New(db).Place(context.Background(), "dan", "leave at door", store.Item{SKU: "mug", Qty: 1})
	if o, _ := f.order(id); err != nil || o.note != "leave at door" {
		t.Errorf("Place with a note stored %+v, %v", o, err)
	}
}

func TestPlaceRollsBackWhenAnItemFails(t *testing.T) {
	db, f := newFakeDB(t)
	_, err := store.New(db).Place(context.Background(), "eva", "", store.Item{SKU: "pen", Qty: 1}, store.Item{SKU: "broken", Qty: 0})
	if !errors.Is(err, errCheck) {
		t.Fatalf("Place error = %v, want one wrapping the database's error", err)
	}
	if !strings.Contains(err.Error(), "broken") {
		t.Errorf("error %q should name the failing SKU", err)
	}
	if _, ok := f.order(1); ok {
		t.Error("the order is still there: the transaction was not rolled back")
	}
	if events := f.events(); events[len(events)-1] != "ROLLBACK" {
		t.Errorf("statements = %v, want a ROLLBACK at the end", events)
	}
}

func TestPlaceWithoutItems(t *testing.T) {
	db, f := newFakeDB(t)
	_, err := store.New(db).Place(context.Background(), "fred", "")
	if !errors.Is(err, store.ErrEmptyOrder) {
		t.Errorf("Place() error = %v, want store.ErrEmptyOrder", err)
	}
	if n := f.queryCount(); n != 0 {
		t.Errorf("Place() ran %d statements, want 0", n)
	}
}

func TestOptionsSetTheTimeoutOfEveryCall(t *testing.T) {
	db, f := newFakeDB(t)
	id := f.seed("gil", "new", nil)
	ctx := context.Background()
	_, _ = store.New(db).Get(ctx, id)
	if left := f.lastDeadline(); left <= time.Second || left > store.DefaultTimeout {
		t.Errorf("default: the statement had %v left, want about %v", left, store.DefaultTimeout)
	}
	_, _ = store.New(db, store.WithTimeout(time.Minute), store.WithTimeout(300*time.Millisecond)).ByStatus(ctx, "new")
	if left := f.lastDeadline(); left <= 0 || left > 300*time.Millisecond {
		t.Errorf("WithTimeout(1m), WithTimeout(300ms): %v left, want at most 300ms (the last option wins)", left)
	}
	_, _ = store.New(db, store.WithTimeout(200*time.Millisecond)).Place(ctx, "gil", "", store.Item{SKU: "x", Qty: 1})
	if left := f.lastDeadline(); left <= 0 || left > 200*time.Millisecond {
		t.Errorf("Place with WithTimeout(200ms): %v left, want at most 200ms", left)
	}
}
