// Package editor is a tiny text editor with undo.
package editor

import "errors"

var (
	// ErrOutOfRange means a position or a range falls outside the text.
	ErrOutOfRange = errors.New("out of range")
	// ErrNothingToUndo means there is no edit to undo.
	ErrNothingToUndo = errors.New("nothing to undo")
	// ErrNothingToRedo means there is no undone edit to redo.
	ErrNothingToRedo = errors.New("nothing to redo")
)
