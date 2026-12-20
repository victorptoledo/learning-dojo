package sheet

import "errors"

// Snapshot is what a Sheet needs to come back to this moment. todo: readable only by the Sheet.
type Snapshot struct{}

// Cell is one cell of the sheet. todo: see README.md.
type Cell struct{}

// Sheet holds the cells.
type Sheet struct{}

// New returns an empty sheet.
func New() *Sheet { return &Sheet{} }

// Set sets a cell to a number, a formula starting with '=', or "" to clear it, and returns
// the cells whose value changed.
func (s *Sheet) Set(name, input string) ([]string, error) { return nil, errors.New("todo") }

// Value is the value of a cell; an empty cell is 0.
func (s *Sheet) Value(name string) float64 { return 0 }

// Input is what was typed in a cell, or "".
func (s *Sheet) Input(name string) string { return "" }

// Save takes a snapshot of the inputs and styles.
func (s *Sheet) Save() *Snapshot { return &Snapshot{} }

// Restore brings the sheet back to a snapshot.
func (s *Sheet) Restore(snapshot *Snapshot) {}

// SetStyle gives a cell a look.
func (s *Sheet) SetStyle(name string, bold bool, color string) error { return errors.New("todo") }

// StyleOf is the look of a cell.
func (s *Sheet) StyleOf(name string) *Style { return &Style{} }

// DistinctStyles is how many Style values exist, the plain one included.
func (s *Sheet) DistinctStyles() int { return 0 }
