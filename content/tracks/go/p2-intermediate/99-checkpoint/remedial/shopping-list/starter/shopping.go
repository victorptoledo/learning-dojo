// Package shopping reads, filters and prints shopping lists.
package shopping

import "io"

// Item is one line of the list.
type Item struct {
	Quantity int
	Name     string
}

// Rule decides whether an item stays.
type Rule interface {
	Keep(item Item) bool
}

// RuleFunc makes a Rule of a function.
type RuleFunc func(Item) bool

// Keep calls f.
func (f RuleFunc) Keep(item Item) bool {
	panic("todo: write RuleFunc.Keep")
}

// AtLeast keeps the items with this quantity or more.
type AtLeast int

// Keep compares the quantity.
func (n AtLeast) Keep(item Item) bool {
	panic("todo: write AtLeast.Keep")
}

// Read returns the items of a list, or an error for its first bad line.
func Read(r io.Reader) ([]Item, error) {
	panic("todo: write Read")
}

// Choose returns the items that every rule keeps.
func Choose(items []Item, rules ...Rule) []Item {
	panic("todo: write Choose")
}

// Total adds up value over the items.
func Total[T any](items []T, value func(T) int) int {
	panic("todo: write Total")
}

// Print writes one line per item.
func Print(w io.Writer, items []Item) error {
	panic("todo: write Print")
}
