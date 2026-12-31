// Package shopping reads, filters and prints shopping lists.
package shopping

import (
	"bufio"
	"fmt"
	"io"
	"strconv"
	"strings"
)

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
	return f(item)
}

// AtLeast keeps the items with this quantity or more.
type AtLeast int

// Keep compares the quantity.
func (n AtLeast) Keep(item Item) bool {
	return item.Quantity >= int(n)
}

// Read returns the items of a list, or an error for its first bad line.
func Read(r io.Reader) ([]Item, error) {
	var items []Item
	scanner := bufio.NewScanner(r)
	for number := 1; scanner.Scan(); number++ {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		item, err := parse(line)
		if err != nil {
			return nil, fmt.Errorf("line %d: %w", number, err)
		}
		items = append(items, item)
	}
	// Scan also returns false when reading fails.
	if err := scanner.Err(); err != nil {
		return nil, fmt.Errorf("read list: %w", err)
	}
	return items, nil
}

func parse(line string) (Item, error) {
	count, name, _ := strings.Cut(line, " ")
	quantity, err := strconv.Atoi(count)
	if err != nil {
		return Item{}, err
	}
	if quantity < 1 {
		return Item{}, fmt.Errorf("quantity %d is below 1", quantity)
	}
	name = strings.TrimSpace(name)
	if name == "" {
		return Item{}, fmt.Errorf("no name after %q", count)
	}
	return Item{quantity, name}, nil
}

// Choose returns the items that every rule keeps.
func Choose(items []Item, rules ...Rule) []Item {
	var chosen []Item
	for _, item := range items {
		if keepsAll(item, rules) {
			chosen = append(chosen, item)
		}
	}
	return chosen
}

func keepsAll(item Item, rules []Rule) bool {
	for _, rule := range rules {
		if !rule.Keep(item) {
			return false
		}
	}
	return true
}

// Total adds up value over the items.
func Total[T any](items []T, value func(T) int) int {
	total := 0
	for _, item := range items {
		total += value(item)
	}
	return total
}

// Print writes one line per item.
func Print(w io.Writer, items []Item) error {
	for _, item := range items {
		if _, err := fmt.Fprintf(w, "%d x %s\n", item.Quantity, item.Name); err != nil {
			return fmt.Errorf("print list: %w", err)
		}
	}
	return nil
}
