package editor

import (
	"fmt"
	"strings"
)

// TextEditor is a tiny text editor with undo. Every edit copies the whole text first so that
// undo can put it back, the history is a list of strings kept in step by hand, and there is
// no redo. A new kind of edit means another method that remembers to do all three.
type TextEditor struct {
	text      string
	snapshots []string
	history   []string
}

// Insert puts fragment at position at.
func (e *TextEditor) Insert(at int, fragment string) error {
	if at < 0 || at > len(e.text) {
		return fmt.Errorf("position %d: %w", at, ErrOutOfRange)
	}
	e.snapshots = append(e.snapshots, e.text)
	e.text = e.text[:at] + fragment + e.text[at:]
	e.history = append(e.history, fmt.Sprintf("insert %d", len(fragment)))
	return nil
}

// Delete removes length bytes at position at.
func (e *TextEditor) Delete(at, length int) error {
	if at < 0 || length < 0 || at+length > len(e.text) {
		return fmt.Errorf("range %d+%d: %w", at, length, ErrOutOfRange)
	}
	e.snapshots = append(e.snapshots, e.text)
	e.text = e.text[:at] + e.text[at+length:]
	e.history = append(e.history, fmt.Sprintf("delete %d", length))
	return nil
}

// ReplaceAll replaces every target with replacement.
func (e *TextEditor) ReplaceAll(target, replacement string) error {
	e.snapshots = append(e.snapshots, e.text)
	e.text = strings.ReplaceAll(e.text, target, replacement)
	e.history = append(e.history, "replace "+target+"->"+replacement)
	return nil
}

// Undo goes back one edit.
func (e *TextEditor) Undo() error {
	if len(e.snapshots) == 0 {
		return ErrNothingToUndo
	}
	e.text = e.snapshots[len(e.snapshots)-1]
	e.snapshots = e.snapshots[:len(e.snapshots)-1]
	e.history = e.history[:len(e.history)-1]
	return nil
}

// Text is the current text.
func (e *TextEditor) Text() string { return e.text }

// History describes the edits in effect, oldest first.
func (e *TextEditor) History() []string { return append([]string(nil), e.history...) }
