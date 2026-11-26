// Characterisation tests: they pin today's behaviour of TextEditor, so they pass before and
// after the refactoring. Keep them green while you move the code.
package editor_test

import (
	"errors"
	"slices"
	"testing"

	"dojo/editor"
)

func TestEditsChangeTheTextAndTheHistory(t *testing.T) {
	var e editor.TextEditor
	_ = e.Insert(0, "hello world")
	_ = e.Delete(5, 6)
	_ = e.Insert(5, ", dojo")
	_ = e.ReplaceAll("o", "0")
	if e.Text() != "hell0, d0j0" {
		t.Errorf("Text() = %q", e.Text())
	}
	if want := []string{"insert 11", "delete 6", "insert 6", "replace o->0"}; !slices.Equal(e.History(), want) {
		t.Errorf("History() = %v", e.History())
	}
}

func TestUndoGoesBackOneEditAtATime(t *testing.T) {
	var e editor.TextEditor
	_ = e.Insert(0, "abc")
	_ = e.Delete(0, 1)
	_ = e.Undo()
	if e.Text() != "abc" {
		t.Errorf("Text() = %q", e.Text())
	}
	_ = e.Undo()
	if e.Text() != "" {
		t.Errorf("Text() = %q", e.Text())
	}
	if err := e.Undo(); !errors.Is(err, editor.ErrNothingToUndo) {
		t.Errorf("got %v", err)
	}
}

func TestEditsOutOfRangeAreRefusedAndNotRecorded(t *testing.T) {
	var e editor.TextEditor
	_ = e.Insert(0, "abc")
	if err := e.Insert(4, "x"); !errors.Is(err, editor.ErrOutOfRange) {
		t.Errorf("got %v", err)
	}
	if err := e.Delete(2, 5); !errors.Is(err, editor.ErrOutOfRange) {
		t.Errorf("got %v", err)
	}
	if !slices.Equal(e.History(), []string{"insert 3"}) {
		t.Errorf("History() = %v", e.History())
	}
}
