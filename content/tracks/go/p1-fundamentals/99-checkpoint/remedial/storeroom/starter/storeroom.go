// Package storeroom keeps count of the things in a room.
package storeroom

import "errors"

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
	panic("todo: write ShortageError.Error")
}

// Room holds items. Its zero value is an empty room, ready to use.
type Room struct {
	counts map[string]int
}

// Put adds count of an item.
func (r *Room) Put(item string, count int) error {
	panic("todo: write Put")
}

// Count returns how many of an item there are.
func (r *Room) Count(item string) int {
	panic("todo: write Count")
}

// Take removes count of an item, or changes nothing and returns an error.
func (r *Room) Take(item string, count int) error {
	panic("todo: write Take")
}

// TakeAll takes one of each item and joins the errors of those it could not take.
func (r *Room) TakeAll(items ...string) error {
	panic("todo: write TakeAll")
}
