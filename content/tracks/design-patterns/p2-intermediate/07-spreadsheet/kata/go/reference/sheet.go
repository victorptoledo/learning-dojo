package sheet

import (
	"fmt"
	"maps"
	"regexp"
	"slices"
	"strconv"
	"strings"
)

var (
	namePattern  = regexp.MustCompile(`^[A-Z][1-9][0-9]?$`)
	inputPattern = regexp.MustCompile(`^-?[0-9]+(\.[0-9]+)?$`)
)

// Snapshot is an opaque memento: only the Sheet reads it.
type Snapshot struct {
	inputs map[string]string
	styles map[string]*Style
}

// Sheet is the mediator between cells, and the originator of snapshots (Memento).
type Sheet struct {
	cells  map[string]*Cell
	styles *styles
	styled map[string]*Style
}

// New returns an empty sheet.
func New() *Sheet {
	return &Sheet{cells: map[string]*Cell{}, styles: newStyles(), styled: map[string]*Style{}}
}

// Set sets a cell to a number, a formula starting with '=', or "" to clear it. It returns the
// cells whose value changed, each after the cells it depends on.
func (s *Sheet) Set(name, input string) ([]string, error) {
	if err := checkName(name); err != nil {
		return nil, err
	}
	cell, err := parseCell(input)
	if err != nil {
		return nil, err
	}
	previous := s.cells[name]
	oldValue := s.Value(name)
	s.put(name, cell)
	if cell != nil && s.reaches(name, name, map[string]bool{}) {
		s.put(name, previous)
		return nil, fmt.Errorf("the formula of %s would refer to itself", name)
	}
	order := s.affected(name)
	before := map[string]float64{}
	for _, each := range order {
		if each == name {
			before[each] = oldValue
		} else {
			before[each] = s.Value(each)
		}
	}
	for _, each := range order {
		s.recompute(each)
	}
	changed := []string{}
	for _, each := range order {
		if before[each] != s.Value(each) {
			changed = append(changed, each)
		}
	}
	return changed, nil
}

// Value is the value of a cell; an empty cell is 0.
func (s *Sheet) Value(name string) float64 {
	if cell, ok := s.cells[name]; ok {
		return cell.value
	}
	return 0
}

// Input is what was typed in a cell, or "".
func (s *Sheet) Input(name string) string {
	if cell, ok := s.cells[name]; ok {
		return cell.input
	}
	return ""
}

// Save takes a snapshot of the inputs and styles.
func (s *Sheet) Save() *Snapshot {
	inputs := map[string]string{}
	for name, cell := range s.cells {
		inputs[name] = cell.input
	}
	return &Snapshot{inputs: inputs, styles: maps.Clone(s.styled)}
}

// Restore brings the sheet back to a snapshot.
func (s *Sheet) Restore(snapshot *Snapshot) {
	s.cells = map[string]*Cell{}
	for name, input := range snapshot.inputs {
		cell, _ := parseCell(input)
		s.cells[name] = cell
	}
	s.styled = maps.Clone(snapshot.styles)
	done := map[string]bool{}
	for _, name := range slices.Sorted(maps.Keys(s.cells)) {
		s.evaluate(name, done)
	}
}

// SetStyle gives a cell a look.
func (s *Sheet) SetStyle(name string, bold bool, color string) error {
	if err := checkName(name); err != nil {
		return err
	}
	s.styled[name] = s.styles.of(bold, color)
	return nil
}

// StyleOf is the look of a cell, shared with every cell that looks the same.
func (s *Sheet) StyleOf(name string) *Style {
	if style, ok := s.styled[name]; ok {
		return style
	}
	return s.styles.plain
}

// DistinctStyles is how many Style values exist, the plain one included.
func (s *Sheet) DistinctStyles() int { return len(s.styles.pool) }

func (s *Sheet) put(name string, cell *Cell) {
	if cell == nil {
		delete(s.cells, name)
	} else {
		s.cells[name] = cell
	}
}

func (s *Sheet) reaches(start, target string, seen map[string]bool) bool {
	cell, ok := s.cells[start]
	if !ok {
		return false
	}
	for _, r := range cell.formula.Refs() {
		if r == target {
			return true
		}
		if !seen[r] {
			seen[r] = true
			if s.reaches(r, target, seen) {
				return true
			}
		}
	}
	return false
}

func (s *Sheet) affected(start string) []string {
	dirty := map[string]bool{}
	s.collect(start, dirty)
	var order []string
	placed := map[string]bool{}
	for _, name := range slices.Sorted(maps.Keys(dirty)) {
		s.visit(name, dirty, placed, &order)
	}
	return order
}

func (s *Sheet) collect(name string, dirty map[string]bool) {
	if dirty[name] {
		return
	}
	dirty[name] = true
	for other, cell := range s.cells {
		if slices.Contains(cell.formula.Refs(), name) {
			s.collect(other, dirty)
		}
	}
}

func (s *Sheet) visit(name string, dirty, placed map[string]bool, order *[]string) {
	if placed[name] {
		return
	}
	if cell, ok := s.cells[name]; ok {
		for _, r := range cell.formula.Refs() {
			if dirty[r] {
				s.visit(r, dirty, placed, order)
			}
		}
	}
	placed[name] = true
	*order = append(*order, name)
}

func (s *Sheet) recompute(name string) {
	if cell, ok := s.cells[name]; ok {
		cell.value = cell.formula.Eval(s.Value)
	}
}

func (s *Sheet) evaluate(name string, done map[string]bool) {
	if done[name] {
		return
	}
	done[name] = true
	cell, ok := s.cells[name]
	if !ok {
		return
	}
	for _, r := range cell.formula.Refs() {
		s.evaluate(r, done)
	}
	s.recompute(name)
}

func checkName(name string) error {
	if !namePattern.MatchString(name) {
		return fmt.Errorf("not a cell name: %s", name)
	}
	return nil
}

func parseCell(input string) (*Cell, error) {
	switch {
	case input == "":
		return nil, nil
	case strings.HasPrefix(input, "="):
		formula, err := Parse(input[1:])
		if err != nil {
			return nil, err
		}
		return &Cell{input: input, formula: formula}, nil
	case inputPattern.MatchString(input):
		value, _ := strconv.ParseFloat(input, 64)
		return &Cell{input: input, formula: num{value}}, nil
	default:
		return nil, fmt.Errorf("a cell holds a number or a formula starting with '=': %s", input)
	}
}
