package editor

// TextEditor is the old API, kept for its callers: each method builds a command and hands it
// to the editor.
type TextEditor struct {
	editor Editor
}

// Insert puts fragment at position at.
func (e *TextEditor) Insert(at int, fragment string) error {
	return e.editor.Run(Insert{At: at, Fragment: fragment})
}

// Delete removes length bytes at position at.
func (e *TextEditor) Delete(at, length int) error {
	return e.editor.Run(&Delete{At: at, Length: length})
}

// ReplaceAll replaces every target with replacement.
func (e *TextEditor) ReplaceAll(target, replacement string) error {
	return e.editor.Run(&ReplaceAll{Target: target, Replacement: replacement})
}

// Undo goes back one edit.
func (e *TextEditor) Undo() error { return e.editor.Undo() }

// Redo runs the last undone edit again.
func (e *TextEditor) Redo() error { return e.editor.Redo() }

// Text is the current text.
func (e *TextEditor) Text() string { return e.editor.Text() }

// History describes the edits in effect, oldest first.
func (e *TextEditor) History() []string { return e.editor.History() }
