package editor

import (
	"fmt"
	"slices"
	"strings"
)

// Command is an edit as a value: it can be run, undone after running, and described. A
// command whose Execute returns an error must leave the document unchanged.
type Command interface {
	Execute(document *Document) error
	Undo(document *Document)
	Describe() string
}

// Insert puts Fragment at At.
type Insert struct {
	At       int
	Fragment string
}

// Execute inserts the fragment.
func (c Insert) Execute(document *Document) error { return document.Insert(c.At, c.Fragment) }

// Undo removes the fragment again.
func (c Insert) Undo(document *Document) { _, _ = document.Delete(c.At, len(c.Fragment)) }

// Describe is "insert <length>".
func (c Insert) Describe() string { return fmt.Sprintf("insert %d", len(c.Fragment)) }

// Delete removes Length bytes at At, and remembers them so undo can put exactly that back.
type Delete struct {
	At, Length int
	removed    string
}

// Execute deletes and remembers what it removed.
func (c *Delete) Execute(document *Document) error {
	removed, err := document.Delete(c.At, c.Length)
	if err != nil {
		return err
	}
	c.removed = removed
	return nil
}

// Undo puts the removed text back.
func (c *Delete) Undo(document *Document) { _ = document.Insert(c.At, c.removed) }

// Describe is "delete <length>".
func (c *Delete) Describe() string { return fmt.Sprintf("delete %d", c.Length) }

// ReplaceAll replaces every Target with Replacement, and remembers the text before: replacing
// is not reversible in general.
type ReplaceAll struct {
	Target, Replacement string
	before              string
}

// Execute replaces and remembers the text before.
func (c *ReplaceAll) Execute(document *Document) error {
	c.before = document.Text()
	document.ReplaceWith(strings.ReplaceAll(c.before, c.Target, c.Replacement))
	return nil
}

// Undo puts the old text back.
func (c *ReplaceAll) Undo(document *Document) { document.ReplaceWith(c.before) }

// Describe is "replace <target>-><replacement>".
func (c *ReplaceAll) Describe() string { return "replace " + c.Target + "->" + c.Replacement }

// Macro is a composite: several commands that run, and undo, as one.
type Macro struct {
	name  string
	steps []Command
}

// NewMacro groups steps under name.
func NewMacro(name string, steps ...Command) *Macro {
	return &Macro{name: name, steps: slices.Clone(steps)}
}

// Execute runs the steps in order; if one fails, it undoes the ones already run.
func (m *Macro) Execute(document *Document) error {
	for i, step := range m.steps {
		if err := step.Execute(document); err != nil {
			for _, done := range slices.Backward(m.steps[:i]) {
				done.Undo(document)
			}
			return err
		}
	}
	return nil
}

// Undo undoes the steps in reverse.
func (m *Macro) Undo(document *Document) {
	for _, step := range slices.Backward(m.steps) {
		step.Undo(document)
	}
}

// Describe is the macro's name.
func (m *Macro) Describe() string { return m.name }
