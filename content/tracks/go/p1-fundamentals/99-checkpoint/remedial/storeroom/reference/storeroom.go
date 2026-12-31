// Package storeroom keeps count of the things in a room.
package storeroom

import (
	"errors"
	"fmt"
)

// Errors a caller can look for with errors.Is.
var (
	ErrUnknownItem = errors.New("unknown item")
	ErrBadCount    = errors.New("count must be at least 1")
)

// ShortageError reports that there is less of an item than somebody wants.
type ShortageError struct {
	Item       string
	Want, Have int
}

func (e *ShortageError) Error() string {
	return fmt.Sprintf("%s: want %d, have %d", e.Item, e.Want, e.Have)
}

// Room holds items. Its zero value is an empty room, ready to use.
type Room struct {
	counts map[string]int
}

// Put adds count of an item.
func (r *Room) Put(item string, count int) error {
	if count < 1 {
		return fmt.Errorf("put %q: %w", item, ErrBadCount)
	}
	if r.counts == nil {
		r.counts = map[string]int{}
	}
	r.counts[item] += count
	return nil
}

// Count returns how many of an item there are.
func (r *Room) Count(item string) int {
	return r.counts[item]
}

// Take removes count of an item, or changes nothing and returns an error.
func (r *Room) Take(item string, count int) error {
	if count < 1 {
		return fmt.Errorf("take %q: %w", item, ErrBadCount)
	}
	have, known := r.counts[item]
	if !known {
		return fmt.Errorf("take %q: %w", item, ErrUnknownItem)
	}
	if have < count {
		return &ShortageError{Item: item, Want: count, Have: have}
	}
	r.counts[item] = have - count
	return nil
}

// TakeAll takes one of each item and joins the errors of those it could not take.
func (r *Room) TakeAll(items ...string) error {
	var failures []error
	for _, item := range items {
		failures = append(failures, r.Take(item, 1))
	}
	return errors.Join(failures...)
}
