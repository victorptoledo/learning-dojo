// Package ledger is billing's book of charges. Do not change it.
package ledger

import (
	"fmt"
	"slices"
)

// Entry is one posted line.
type Entry struct {
	ID, CustomerID, Reference string
	AmountCents               int64
}

// Ledger is ready to use as its zero value.
type Ledger struct {
	entries []Entry
}

func (l *Ledger) Post(customerID, reference string, amountCents int64) string {
	id := fmt.Sprintf("CH-%d", len(l.entries)+1)
	l.entries = append(l.entries, Entry{ID: id, CustomerID: customerID, Reference: reference, AmountCents: amountCents})
	return id
}

func (l *Ledger) Entries() []Entry {
	return slices.Clone(l.entries)
}
